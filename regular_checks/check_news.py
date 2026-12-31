"""
Background Task Scheduler & Collector Worker for @SRHXtra.
Runs periodic RSS feeds, database refreshes, alert generation and the
review-only AI draft queue.
Note: set_up_story_box() is intentionally NOT called here. It already runs when the website starts
(app.py). Calling it on every check would rebuild tables,
copy the player list and tidy old stories again on every tick.
"""
import time
from news_collectors.collect_news import collect_fresh_stories
from saved_stories.story_storage import leave_a_note, enqueue_post_story
from ai_writer.draft_pipeline import run_draft_pipeline
from helpers.log_books import problems_diary


def run_news_cycle():
    """One full cycle shared by the dashboard, phone bot and nightly job.

    Polls feeds, queues each unique fresh story for AI drafting, then processes
    a bounded batch of the draft queue. Drafting is strictly best-effort: an
    article or Gemini failure never breaks news collection or phone alerts.
    """
    result = collect_fresh_stories()
    fresh_stories = getattr(result, "fresh_stories", None) or []
    queued = 0
    for story in fresh_stories:
        try:
            if enqueue_post_story(story):
                queued += 1
        except Exception as exc:
            problems_diary.warning(
                f"Could not queue story for AI draft: {type(exc).__name__}."
            )
    draft_summary = {
        "configured": False,
        "processed": 0,
        "drafted": 0,
        "skipped": 0,
        "rejected": 0,
        "failed": 0,
        "deferred": 0,
        "paused": False,
        "outcomes": [],
    }
    try:
        draft_summary = run_draft_pipeline()
    except Exception as exc:
        problems_diary.error(f"AI draft batch failed: {type(exc).__name__}.")
    try:
        result.queued_drafts = queued
        result.ai_drafts = draft_summary
    except Exception:
        pass
    items_added = int(result)
    leave_a_note(
        f"✅ News check finished. {items_added} new Sunrisers updates captured.",
        "SYSTEM",
    )
    return result


def do_one_news_check():
    """Check all the news websites once, save anything fresh about our players."""
    return run_news_cycle()


if __name__ == "__main__":
    print("🚀 Checking the news for Sunrisers fans...")
    items = do_one_news_check()
    print(f"Done. Saved {int(items)} fresh stories.")

# Old names, kept so older guides and tests still work.
run_collector_cycle = do_one_news_check
