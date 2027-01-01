"""Bounded worker that turns queued fresh stories into review-only X drafts.

One story is claimed at a time from `post_drafts`, its linked article is read
safely, Gemini drafts or skips it, and the outcome is stored back on the same
row. Permanent failures are retried with a cooldown up to the storage attempt
limit; transient Gemini outages return the story to the queue with a short
backoff without spending an attempt. Nothing here talks to X/Twitter.
"""
from __future__ import annotations

import json

from ai_writer.article_reader import read_article_for_story
from ai_writer.gemini_writer import (
    GeminiError,
    generate_post_draft,
    what_are_our_ai_draft_settings,
)
from helpers.log_books import news_diary, problems_diary
from saved_stories.story_storage import (
    POST_DRAFT_TRANSIENT_BACKOFF_SECS,
    claim_next_post_draft,
    finish_post_draft,
    release_post_draft_claim,
)


def _row_to_story(row):
    matched_targets = []
    raw_targets = row.get("matched_targets")
    if raw_targets:
        try:
            parsed = json.loads(raw_targets)
            if isinstance(parsed, list):
                matched_targets = [t for t in parsed if isinstance(t, dict)]
        except Exception:
            matched_targets = []
    return {
        "story_key": row.get("story_key") or "",
        "title": row.get("source_title") or "",
        "source": row.get("source_name") or "",
        "summary": row.get("source_summary") or "",
        "link": row.get("source_link") or "",
        "published_at": row.get("published_at") or "",
        "pub_timestamp": row.get("story_ts") or 0.0,
        "matched_targets": matched_targets,
    }


def _article_record(article):
    article = dict(article or {})
    return {
        "article_url": article.get("resolved_url") or article.get("url") or "",
        "article_title": str(article.get("title") or "")[:300],
        "extraction_status": article.get("extraction_status") or "rss_fallback",
        "extraction_note": str(article.get("note") or "")[:200],
        "byline": str(article.get("byline") or "")[:160],
    }


def _clean_reasons(reasons):
    return "; ".join(str(r) for r in (reasons or []))[:500]


def _handle_gemini_failure(row, article_info, exc):
    draft_id = row.get("id")
    message = str(exc)[:300]
    if getattr(exc, "is_config_error", False):
        release_post_draft_claim(draft_id, message)
        problems_diary.error(f"AI drafting paused (configuration issue): {message}")
        return {"id": draft_id, "status": "config_error", "error": message}
    if getattr(exc, "transient", False):
        release_post_draft_claim(
            draft_id,
            message,
            retry_after_secs=POST_DRAFT_TRANSIENT_BACKOFF_SECS,
        )
        news_diary.warning(
            f"AI drafting deferred after transient Gemini issue for "
            f"'{str(row.get('source_title') or '')[:60]}' ({message}); "
            f"it stays queued for the next cycle."
        )
        return {"id": draft_id, "status": "deferred", "error": message}
    finish_post_draft(
        draft_id,
        "failed",
        article=article_info,
        error_message=message,
    )
    news_diary.warning(
        f"AI drafting attempt failed for '{str(row.get('source_title') or '')[:60]}' "
        f"({message}); it stays eligible for a bounded retry."
    )
    return {"id": draft_id, "status": "failed", "error": message}


def _process_claimed_draft(row, settings):
    draft_id = row.get("id")
    story = _row_to_story(row)
    article = read_article_for_story(story)
    article_info = _article_record(article)
    try:
        outcome = generate_post_draft(story, article, settings=settings)
    except GeminiError as exc:
        return _handle_gemini_failure(row, article_info, exc)

    status = outcome.get("status")
    result = outcome.get("result") or {}
    model = outcome.get("model") or settings.get("model")

    if status == "drafted":
        draft_text = result.get("draft_text") or ""
        saved = finish_post_draft(
            draft_id,
            "draft",
            article=article_info,
            result=result,
            draft_text=draft_text,
            char_count=outcome.get("char_count") or 0,
            model=model,
        )
        if not saved:
            return {"id": draft_id, "status": "failed", "error": "draft could not be saved"}
        news_diary.info(
            f"AI draft ready ({result.get('angle_type')}, {outcome.get('char_count')} chars): "
            f"{story['title'][:70]}"
        )
        return {
            "id": draft_id,
            "status": "draft",
            "story_key": story["story_key"],
            "title": story["title"],
            "source": story["source"],
            "draft_text": draft_text,
            "angle_type": result.get("angle_type") or "",
        }

    if status == "skipped":
        finish_post_draft(
            draft_id,
            "skipped",
            article=article_info,
            result=result,
            skip_reason="no_relevant_angle",
            model=model,
        )
        return {"id": draft_id, "status": "skipped", "story_key": story["story_key"]}

    finish_post_draft(
        draft_id,
        "rejected",
        article=article_info,
        rejection_reason=_clean_reasons(outcome.get("reasons")),
        model=model,
    )
    return {"id": draft_id, "status": "rejected", "story_key": story["story_key"]}


def run_draft_pipeline(max_drafts=None):
    """Claims and processes a bounded batch of queued stories.

    Returns a summary dict; never raises for per-story failures. When Gemini is
    switched off or not configured, queued stories remain waiting and nothing
    is claimed (so attempts are not burned).
    """
    summary = {
        "configured": False,
        "processed": 0,
        "drafted": 0,
        "skipped": 0,
        "rejected": 0,
        "failed": 0,
        "deferred": 0,
        "paused": False,
        "outcomes": [],
        "drafts": [],
    }
    settings = what_are_our_ai_draft_settings()
    if not settings.get("enabled"):
        return summary
    if not settings.get("api_key"):
        news_diary.info("AI drafting waiting: no Gemini API key configured.")
        return summary

    summary["configured"] = True
    limit = settings.get("max_drafts_per_cycle", 3) if max_drafts is None else max_drafts
    try:
        limit = max(1, min(10, int(limit)))
    except (TypeError, ValueError):
        limit = 3

    consecutive_deferred = 0
    for _ in range(limit):
        row = claim_next_post_draft()
        if not row:
            break
        try:
            outcome = _process_claimed_draft(row, settings)
        except Exception as exc:
            # A claimed row must never stay stuck in 'processing' because of an
            # unexpected bug; mark it failed so the bounded retry policy applies.
            message = f"unexpected error: {type(exc).__name__}"
            finish_post_draft(row.get("id"), "failed", error_message=message)
            problems_diary.error(
                f"AI drafting crashed for story row {row.get('id')}: {type(exc).__name__}."
            )
            outcome = {"id": row.get("id"), "status": "failed", "error": message}
        summary["processed"] += 1
        summary["outcomes"].append(outcome)
        status = outcome.get("status")
        if status == "draft":
            summary["drafted"] += 1
            summary["drafts"].append({
                "id": outcome.get("id"),
                "title": outcome.get("title") or "",
                "source": outcome.get("source") or "",
                "draft_text": outcome.get("draft_text") or "",
                "angle_type": outcome.get("angle_type") or "",
            })
            consecutive_deferred = 0
        elif status == "skipped":
            summary["skipped"] += 1
            consecutive_deferred = 0
        elif status == "rejected":
            summary["rejected"] += 1
            consecutive_deferred = 0
        elif status == "config_error":
            summary["paused"] = True
            break
        elif status == "deferred":
            summary["deferred"] += 1
            consecutive_deferred += 1
            if consecutive_deferred >= 2:
                break
        elif status == "failed":
            summary["failed"] += 1
            consecutive_deferred = 0
    return summary
