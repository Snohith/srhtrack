"""
Friendly phone texts with ready-to-review Sunrisers X drafts.

Sends each AI-written draft to Telegram as soon as the draft pipeline saves it.
Story/article links are no longer sent: the draft itself is what you review,
copy and take to X. Best-effort by design: messaging must never break or slow a
news check — every public function returns a status instead of raising, and
sends are skipped silently when the bot is not configured.

Drafts go out inside the news check (in order, before the check counts as done;
delivery before the cycle is marked complete). Each POST typically takes <1s;
the per-call timeout below bounds the pathological case to
max_alerts × timeout seconds.

Configuration (environment or `.env`; see `.env.example`):
  TELEGRAM_ENABLED=yes|no            master switch (default: yes)
  TELEGRAM_BOT_TOKEN=...             token from @BotFather (secret — never logged)
  TELEGRAM_CHAT_ID=...               target chat / channel id from @userinfobot
  TELEGRAM_MODE=per_article|digest   default per_article (one message per draft;
                                     the legacy value name is kept for config
                                     compatibility); digest sends one combined
                                     message of the cycle's drafts
  TELEGRAM_MAX_ALERTS_PER_CYCLE=10   cap for per-draft mode (1-50); overflow
                                     is collapsed into one digest message.
  TELEGRAM_HEARTBEAT=true|false      quiet-cycle DM when a cycle has no fresh
                                     stories and no drafts

Security notes:
  - Draft text and story titles are untrusted: all interpolated values are
    HTML-escaped, and link previews are disabled so no article card can render.
  - The bot token is a secret: it is never written to logs. Request
    exceptions may embed the request URL (which contains the token), so only
    the exception *type* is logged, never its message. Bot API error
    descriptions are generic strings (e.g. "Bad Request: chat not found")
    and are safe to log.
"""
import html
import os

import requests

from helpers.log_books import problems_diary

PHONE_SEND_TIMEOUT_SECS = 6
PHONE_MAX_MESSAGE_CHARS = 4096
DEFAULT_MAX_PHONE_ALERTS_PER_CHECK = 10
# Raw-character budgets chosen so worst-case HTML escaping (6x for quotes)
# still fits inside Telegram's message cap with the surrounding tags.
_DRAFT_TITLE_RAW_LIMIT = 120
_DRAFT_TEXT_RAW_LIMIT = 280
_DIGEST_TITLE_RAW_LIMIT = 100
_DIGEST_TEXT_RAW_LIMIT = 280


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
    """Env first, Streamlit secrets fallback (Cloud dashboard → Secrets).

    TOML values may be non-strings (e.g. an unquoted numeric chat id),
    so everything is coerced to str. Values are never logged.
    """
    val = os.environ.get(name, "")
    if str(val).strip():
        return str(val).strip()
    try:
        import streamlit as st
        return str(st.secrets.get(name, default) or default).strip()
    except Exception:
        return default


def what_are_our_phone_settings():
    """Reads Telegram settings from env / Streamlit secrets. Never includes secrets in logs."""
    enabled = _secret("TELEGRAM_ENABLED", "true").lower() in (
        "1", "true", "yes", "y", "on",
    )
    token = _secret("TELEGRAM_BOT_TOKEN")
    chat_id = _secret("TELEGRAM_CHAT_ID")
    mode = _secret("TELEGRAM_MODE", "per_article").lower()
    if mode not in ("per_article", "digest"):
        mode = "per_article"
    heartbeat = _secret("TELEGRAM_HEARTBEAT", "true").lower() in (
        "1", "true", "yes", "y", "on",
    )
    try:
        max_alerts = max(1, min(50, int(
            _secret("TELEGRAM_MAX_ALERTS_PER_CYCLE", str(DEFAULT_MAX_PHONE_ALERTS_PER_CHECK)))))
    except (TypeError, ValueError):
        max_alerts = DEFAULT_MAX_PHONE_ALERTS_PER_CHECK
    return {
        "enabled": enabled,
        "token": token,
        "chat_id": chat_id,
        "mode": mode,
        "heartbeat": heartbeat,
        "max_alerts": max_alerts,
    }


def are_phone_alerts_ready():
    """True only when alerting is enabled AND credentials are present."""
    cfg = what_are_our_phone_settings()
    return bool(cfg["enabled"] and cfg["token"] and cfg["chat_id"])


def _clip(text, limit):
    text = str(text or "")
    return text if len(text) <= limit else text[: limit - 1] + "…"


TEAM_SYMBOLS = {
    "Sunrisers Hyderabad": "🟠",
    "Sunrisers Eastern Cape": "🟢",
    "Sunrisers Leeds Men": "🔵",
    "Sunrisers Leeds Women": "🟣",
}


def _team_symbol(franchise):
    return TEAM_SYMBOLS.get(str(franchise or ""), "🟠")


def write_draft_message_for_phone(draft):
    """One Telegram card per ready draft. All values escaped (untrusted).

    The draft sits in a <pre> block so it can be copied cleanly on mobile;
    lengths are clipped before escaping so HTML entities can never be split.
    """
    draft = dict(draft or {})
    title = _clip(
        str(draft.get("title") or draft.get("source_title") or "").strip(),
        _DRAFT_TITLE_RAW_LIMIT,
    )
    draft_text = _clip(
        str(draft.get("draft_text") or "").strip(),
        _DRAFT_TEXT_RAW_LIMIT,
    )
    lines = ["✍️ <b>SRHXtra draft</b>"]
    if title:
        lines.append(f"<i>{html.escape(title)}</i>")
    lines += ["", f"<pre>{html.escape(draft_text)}</pre>"]
    return "\n".join(lines)


def write_drafts_digest_for_phone(drafts):
    """One combined message for digest mode or overflow; stays within Telegram's cap."""
    drafts = [
        draft for draft in (drafts or [])
        if isinstance(draft, dict) and str(draft.get("draft_text") or "").strip()
    ]
    lines = ["✍️ <b>SRHXtra drafts</b>"]
    for index, draft in enumerate(drafts, 1):
        title = _clip(
            str(draft.get("title") or draft.get("source_title") or "").strip(),
            _DIGEST_TITLE_RAW_LIMIT,
        )
        text = _clip(
            str(draft.get("draft_text") or "").strip(),
            _DIGEST_TEXT_RAW_LIMIT,
        )
        block = f"{index}. {title}\n{text}" if title else f"{index}. {text}"
        block = html.escape(block)
        if len("\n\n".join(lines + [block])) > PHONE_MAX_MESSAGE_CHARS - 80:
            remaining = len(drafts) - index + 1
            footer = f"…and {remaining} more in the Drafts tab."
            if len("\n\n".join(lines + [footer])) <= PHONE_MAX_MESSAGE_CHARS:
                lines.append(footer)
            break
        lines.append(block)
    return "\n\n".join(lines)


def send_a_phone_message(text, reply_markup=None):
    """POSTs one message via Bot API. Returns True/False, never raises."""
    cfg = what_are_our_phone_settings()
    if not (cfg["enabled"] and cfg["token"] and cfg["chat_id"]):
        return False
    body = {
        "chat_id": cfg["chat_id"],
        "text": text[:PHONE_MAX_MESSAGE_CHARS],
        "parse_mode": "HTML",
        "link_preview_options": {"is_disabled": True},
    }
    if reply_markup:
        body["reply_markup"] = reply_markup
    try:
        resp = requests.post(
            f"https://api.telegram.org/bot{cfg['token']}/sendMessage",
            json=body,
            timeout=PHONE_SEND_TIMEOUT_SECS,
        )
        try:
            payload = resp.json()
        except Exception:
            payload = {}
        ok = resp.status_code == 200 and bool(payload.get("ok"))
        desc = str(payload.get("description") or "")
        if not ok:
            problems_diary.warning(f"Telegram send failed: HTTP {resp.status_code} {desc}".rstrip())
        return ok
    except Exception as exc:
        # Log only the exception type: messages may embed the request URL,
        # which contains the bot token.
        problems_diary.warning(f"Telegram send failed: {type(exc).__name__}.")
        return False


def write_all_quiet_note(stats=None):
    """Short 'sweep clean' DM so a quiet cycle is distinguishable from a dead
    pipeline. stats={total_polled, failed} comes from the collector."""
    stats = stats or {}
    try:
        total = int(stats.get("total_polled") or 0)
    except (TypeError, ValueError):
        total = 0
    try:
        failed = int(stats.get("failed") or 0)
    except (TypeError, ValueError):
        failed = 0
    if total:
        line = f"All {total} sources scanned — no fresh stories or drafts."
    else:
        line = "Sweep complete — no fresh stories or drafts."
    if failed:
        line += f" ({failed} feed{'s' if failed != 1 else ''} down)"
    return f"✅ {line}\nNothing new since the last check — the watch continues. 🔭"


def tell_phones_about_new_drafts(drafts, quiet=False, stats=None):
    """Dispatches one alert per ready draft (or one digest in digest mode).

    `quiet=True` means the cycle produced no fresh stories and no drafts; if
    heartbeat is enabled one "sweep clean" DM goes out so the owner can tell a
    quiet cycle apart from a dead pipeline. Returns
    {"sent": int, "mode": str, "reason": str}; never raises.
    """
    try:
        raw_drafts = list(drafts or [])
    except TypeError:
        raw_drafts = []
    drafts = [
        draft for draft in raw_drafts
        if isinstance(draft, dict) and str(draft.get("draft_text") or "").strip()
    ]
    cfg = what_are_our_phone_settings()
    if not cfg["enabled"]:
        return {"sent": 0, "mode": cfg["mode"], "reason": "disabled"}
    if not (cfg["token"] and cfg["chat_id"]):
        return {"sent": 0, "mode": cfg["mode"], "reason": "unconfigured"}
    if not drafts:
        if not quiet:
            return {"sent": 0, "mode": cfg["mode"], "reason": "no_drafts"}
        if not cfg["heartbeat"]:
            return {"sent": 0, "mode": cfg["mode"], "reason": "heartbeat_off"}
        ok = send_a_phone_message(write_all_quiet_note(stats))
        return {"sent": 1 if ok else 0, "mode": cfg["mode"], "reason": "heartbeat"}
    sent = 0
    try:
        if cfg["mode"] == "digest":
            if send_a_phone_message(write_drafts_digest_for_phone(drafts)):
                sent = 1
        else:
            batch = drafts[: cfg["max_alerts"]]
            for draft in batch:
                if send_a_phone_message(write_draft_message_for_phone(draft)):
                    sent += 1
            rest = drafts[cfg["max_alerts"]:]
            if rest and send_a_phone_message(write_drafts_digest_for_phone(rest)):
                sent += 1
    except Exception as exc:
        problems_diary.warning(f"Telegram dispatch failed: {type(exc).__name__}.")
    return {"sent": sent, "mode": cfg["mode"], "reason": "ok"}


# Old names, kept so older guides and tests still work.
get_telegram_config = what_are_our_phone_settings
is_telegram_configured = are_phone_alerts_ready
send_telegram_message = send_a_phone_message
notify_new_drafts = tell_phones_about_new_drafts
format_draft_message = write_draft_message_for_phone
format_drafts_digest_message = write_drafts_digest_for_phone
format_heartbeat_message = write_all_quiet_note
FRANCHISE_ACCENTS = TEAM_SYMBOLS
_accent = _team_symbol
TELEGRAM_API_TIMEOUT_SECS = PHONE_SEND_TIMEOUT_SECS
TELEGRAM_MAX_MESSAGE_CHARS = PHONE_MAX_MESSAGE_CHARS
