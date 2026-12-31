"""Gemini REST client and drafting call for SRHXtra X drafts.

Uses the public Gemini `generateContent` REST endpoint with an API key in the
`x-goog-api-key` header. No X/Twitter credentials or posting APIs are used:
every result is a text-only draft saved for human review.
"""
from __future__ import annotations

import json
import os
import random
import re
import time

import requests

from ai_writer.draft_style import (
    STYLE_PROMPT_VERSION,
    build_repair_prompt,
    build_story_prompt,
    build_system_instruction,
    clean_and_validate_generation,
)
from helpers.log_books import news_diary

GEMINI_API_BASE = "https://generativelanguage.googleapis.com/v1beta/models"
DEFAULT_GEMINI_MODEL = "gemini-3.5-flash-lite"
GEMINI_CONNECT_TIMEOUT_SECS = 10
GEMINI_READ_TIMEOUT_SECS = 90
GEMINI_TIMEOUT = (GEMINI_CONNECT_TIMEOUT_SECS, GEMINI_READ_TIMEOUT_SECS)
GEMINI_MAX_OUTPUT_TOKENS = 16384
GEMINI_REQUEST_ATTEMPTS = 2
GEMINI_RETRY_BASE_SECS = 1.0
GEMINI_RETRY_JITTER_SECS = 0.5
GEMINI_TRANSIENT_HTTP_STATUSES = frozenset({408, 429, 500, 502, 503, 504})
DEFAULT_MAX_DRAFTS_PER_CYCLE = 3


class GeminiError(Exception):
    """Safe-to-log Gemini failure (never includes the API key)."""

    def __init__(self, message, http_status=None, transient=False):
        super().__init__(message)
        self.http_status = http_status
        self.transient = bool(transient)

    @property
    def is_config_error(self):
        """True when the request/key/model itself is wrong, so retrying stories is pointless."""
        return self.http_status in (400, 401, 403, 404)


class GeminiResponseError(GeminiError):
    """Gemini answered, but the body was not usable structured output."""


def _load_dotenv(path=".env"):
    """Minimal .env loader (no extra dependency): KEY=VALUE lines only."""
    try:
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        env_path = path if os.path.isabs(path) else os.path.join(base, path)
        if not os.path.exists(env_path):
            return
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, val = line.split("=", 1)
                key, val = key.strip(), val.strip().strip("'\"")
                if key and key not in os.environ:
                    os.environ[key] = val
    except Exception:
        pass


_load_dotenv()


def _secret(name, default=""):
    """Env first, Streamlit secrets fallback. Values are never logged."""
    val = os.environ.get(name, "")
    if str(val).strip():
        return str(val).strip()
    try:
        import streamlit as st
        return str(st.secrets.get(name, default) or default).strip()
    except Exception:
        return default


def what_are_our_ai_draft_settings():
    """Reads AI draft settings from env / Streamlit secrets."""
    enabled = _secret("AI_DRAFTS_ENABLED", "true").lower() in (
        "1", "true", "yes", "y", "on",
    )
    api_key = _secret("GEMINI_API_KEY", "")
    model = _secret("GEMINI_MODEL", DEFAULT_GEMINI_MODEL) or DEFAULT_GEMINI_MODEL
    try:
        max_drafts = max(
            1,
            min(
                10,
                int(
                    _secret(
                        "AI_MAX_DRAFTS_PER_CYCLE",
                        str(DEFAULT_MAX_DRAFTS_PER_CYCLE),
                    )
                ),
            ),
        )
    except (TypeError, ValueError):
        max_drafts = DEFAULT_MAX_DRAFTS_PER_CYCLE
    return {
        "enabled": enabled,
        "api_key": api_key,
        "model": model,
        "max_drafts_per_cycle": max_drafts,
        "prompt_version": STYLE_PROMPT_VERSION,
    }


def are_ai_drafts_ready():
    """True only when drafts are enabled and a Gemini API key is present."""
    cfg = what_are_our_ai_draft_settings()
    return bool(cfg["enabled"] and cfg["api_key"])


def _model_url(model):
    name = str(model or "").strip()
    if name.startswith("models/"):
        name = name[len("models/"):]
    if not re.fullmatch(r"[A-Za-z0-9._-]+", name or ""):
        raise GeminiError("invalid Gemini model name", http_status=400)
    return f"{GEMINI_API_BASE}/{name}:generateContent"


def _generation_config(model):
    """JSON output plus the thinking setting configured for each model family."""
    config = {
        "responseMimeType": "application/json",
        "maxOutputTokens": GEMINI_MAX_OUTPUT_TOKENS,
    }
    name = str(model or "").strip().lower()
    if name.startswith("models/"):
        name = name[len("models/"):]
    if name.startswith(("gemini-3", "gemini-4", "gemini-helium")):
        # High is the deepest thinking level Flash-Lite supports and gives the
        # draft the most reasoning headroom; the cap includes thinking tokens.
        config["thinkingConfig"] = {"thinkingLevel": "high"}
    elif name.startswith("gemini-2.5-flash"):
        config["thinkingConfig"] = {"thinkingBudget": 0}
    return config


def _retry_wait_secs(attempt):
    base = GEMINI_RETRY_BASE_SECS * (2 ** attempt)
    return base + random.uniform(0, GEMINI_RETRY_JITTER_SECS)


def _extract_candidate_text(payload):
    candidates = payload.get("candidates") or []
    if not candidates:
        feedback = payload.get("promptFeedback") or {}
        reason = str(feedback.get("blockReason") or "no_candidates")
        raise GeminiResponseError(f"Gemini returned no candidates ({reason})")
    content = candidates[0].get("content") or {}
    parts = content.get("parts") or []
    texts = []
    for part in parts:
        if not isinstance(part, dict) or part.get("thought"):
            continue
        text = part.get("text")
        if text:
            texts.append(str(text))
    combined = "\n".join(texts).strip()
    if not combined:
        finish_reason = str(candidates[0].get("finishReason") or "").strip()
        suffix = f" ({finish_reason})" if finish_reason else ""
        raise GeminiResponseError(f"Gemini returned empty text{suffix}")
    return combined


def parse_json_reply(text):
    """Parses the model's JSON reply, tolerating a surrounding code fence."""
    value = str(text or "").strip()
    if value.startswith("```"):
        value = re.sub(r"^```[A-Za-z0-9_-]*\s*", "", value)
        value = re.sub(r"\s*```$", "", value)
    try:
        return json.loads(value)
    except Exception:
        start, end = value.find("{"), value.rfind("}")
        if start != -1 and end > start:
            try:
                return json.loads(value[start: end + 1])
            except Exception:
                pass
    raise GeminiResponseError("Gemini returned invalid JSON")


def call_gemini_json(system_instruction, user_prompt, settings=None):
    """Calls Gemini with JSON output mode and returns the parsed JSON object."""
    settings = settings or what_are_our_ai_draft_settings()
    api_key = str(settings.get("api_key") or "").strip()
    if not api_key:
        raise GeminiError("Gemini API key is not configured")
    model = settings.get("model") or DEFAULT_GEMINI_MODEL
    url = _model_url(model)
    request_body = {
        "systemInstruction": {"parts": [{"text": system_instruction}]},
        "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
        "generationConfig": _generation_config(model),
    }
    for attempt in range(GEMINI_REQUEST_ATTEMPTS):
        try:
            response = requests.post(
                url,
                headers={
                    "x-goog-api-key": api_key,
                    "Content-Type": "application/json",
                },
                json=request_body,
                timeout=GEMINI_TIMEOUT,
            )
        except Exception as exc:
            transient = isinstance(exc, requests.exceptions.RequestException)
            error = GeminiError(
                f"Gemini request failed ({type(exc).__name__})",
                transient=transient,
            )
            # A connection failure fails fast and is worth one quick retry; a
            # read timeout already waited the full read budget and is deferred
            # to the next queue cycle instead of blocking the page again.
            if (
                isinstance(exc, requests.exceptions.ConnectionError)
                and attempt + 1 < GEMINI_REQUEST_ATTEMPTS
            ):
                time.sleep(_retry_wait_secs(attempt))
                continue
            raise error from exc
        status = int(getattr(response, "status_code", 0) or 0)
        if status != 200:
            detail = ""
            try:
                error_body = response.json()
                error_obj = error_body.get("error") if isinstance(error_body, dict) else None
                if isinstance(error_obj, dict):
                    raw_status = str(error_obj.get("status") or "").strip()
                    if re.fullmatch(r"[A-Z0-9_]{1,40}", raw_status):
                        detail = f" {raw_status}"
            except Exception:
                pass
            transient = status in GEMINI_TRANSIENT_HTTP_STATUSES
            error = GeminiError(
                f"Gemini HTTP {status}{detail}".strip(),
                http_status=status,
                transient=transient,
            )
            if transient and attempt + 1 < GEMINI_REQUEST_ATTEMPTS:
                time.sleep(_retry_wait_secs(attempt))
                continue
            raise error
        try:
            payload = response.json()
        except Exception as exc:
            raise GeminiResponseError("Gemini response was not JSON") from exc
        text = _extract_candidate_text(payload)
        return parse_json_reply(text)
    raise GeminiError("Gemini request failed")


def generate_post_draft(story, article, settings=None):
    """Reads the story with Gemini, validates the draft and repairs at most once.

    Returns {"status": "drafted"|"skipped"|"rejected", "result": dict,
             "reasons": list, "char_count": int, "model": str, "repaired": bool}.
    Raises GeminiError for transport/HTTP/JSON failures so the queue can retry.
    """
    settings = settings or what_are_our_ai_draft_settings()
    model = settings.get("model") or DEFAULT_GEMINI_MODEL
    system_instruction = build_system_instruction()
    user_prompt = build_story_prompt(story, article)

    raw = call_gemini_json(system_instruction, user_prompt, settings=settings)
    cleaned, errors, char_count = clean_and_validate_generation(raw, story, article)
    repaired = False
    if errors:
        repaired = True
        repair_prompt = build_repair_prompt(story, article, raw, errors)
        raw_repaired = call_gemini_json(system_instruction, repair_prompt, settings=settings)
        cleaned, errors, char_count = clean_and_validate_generation(
            raw_repaired, story, article
        )
        if errors:
            return {
                "status": "rejected",
                "result": cleaned if isinstance(cleaned, dict) else {},
                "reasons": errors,
                "char_count": char_count,
                "model": model,
                "repaired": True,
            }
    if not cleaned.get("has_relevant_angle"):
        news_diary.info("AI draft skipped: no relevant SRH angle in story.")
        return {
            "status": "skipped",
            "result": cleaned,
            "reasons": [],
            "char_count": 0,
            "model": model,
            "repaired": repaired,
        }
    return {
        "status": "drafted",
        "result": cleaned,
        "reasons": [],
        "char_count": char_count,
        "model": model,
        "repaired": repaired,
    }
