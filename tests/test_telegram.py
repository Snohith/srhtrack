"""
Telegram draft-alert tests for @SRHXtra (no network, no production DB).

Covers helpers/phone_alerts.py dispatch/formatting/escaping/security behaviour,
the news-cycle wiring that replaced story links with ready draft text, and the
_RssResult backwards-compatible extension.
"""
import pytest

from helpers import phone_alerts as tg
from news_collectors.collect_news import _RssResult

DRAFT = {
    "id": 1,
    "title": "Abhishek Sharma smashes fifty",
    "source": "Test Source",
    "draft_text": "STAT: Abhishek Sharma smashes a 30-ball fifty for #SRH.\n\n[via @ESPNcricinfo]",
    "angle_type": "stat",
    "link": "https://example.com/story-1",  # must never be forwarded
    "source_link": "https://example.com/story-1",
}


@pytest.fixture()
def tg_env(monkeypatch):
    """Hermetic Telegram env: configured per-draft by default."""
    monkeypatch.setenv("TELEGRAM_ENABLED", "true")
    monkeypatch.setenv("TELEGRAM_BOT_TOKEN", "test-token")
    monkeypatch.setenv("TELEGRAM_CHAT_ID", "12345")
    monkeypatch.setenv("TELEGRAM_MODE", "per_article")
    monkeypatch.setenv("TELEGRAM_MAX_ALERTS_PER_CYCLE", "10")
    monkeypatch.setenv("TELEGRAM_HEARTBEAT", "true")
    return monkeypatch


def _ok_post(calls):
    def _post(url, **kwargs):
        body = kwargs.get("json") if kwargs.get("json") is not None else kwargs.get("data")
        calls.append({"url": url, "body": body})
        assert "test-token" in url  # token goes in the URL path (Bot API scheme)

        class _Resp:
            status_code = 200

            @staticmethod
            def json():
                return {"ok": True}

        return _Resp()

    return _post


def test_disabled_sends_nothing(monkeypatch, tg_env):
    monkeypatch.setenv("TELEGRAM_ENABLED", "false")
    monkeypatch.setattr(tg.requests, "post", lambda *a, **k: (_ for _ in ()).throw(AssertionError("no HTTP when disabled")))
    res = tg.tell_phones_about_new_drafts([DRAFT])
    assert res == {"sent": 0, "mode": "per_article", "reason": "disabled"}


def test_unconfigured_sends_nothing(monkeypatch, tg_env):
    monkeypatch.delenv("TELEGRAM_BOT_TOKEN")
    monkeypatch.setattr(tg.requests, "post", lambda *a, **k: (_ for _ in ()).throw(AssertionError("no HTTP when unconfigured")))
    res = tg.tell_phones_about_new_drafts([DRAFT])
    assert res["sent"] == 0 and res["reason"] == "unconfigured"
    assert tg.are_phone_alerts_ready() is False


def test_empty_cycle_sends_heartbeat(tg_env, monkeypatch):
    calls = []
    monkeypatch.setattr(tg.requests, "post", _ok_post(calls))
    res = tg.tell_phones_about_new_drafts(
        [], quiet=True, stats={"total_polled": 268, "failed": 2}
    )
    assert res == {"sent": 1, "mode": "per_article", "reason": "heartbeat"}
    assert len(calls) == 1
    body = calls[0]["body"]
    assert "All 268 sources scanned" in body["text"] and "2 feeds down" in body["text"]
    assert body["parse_mode"] == "HTML"
    assert body["link_preview_options"] == {"is_disabled": True}
    assert "https://" not in body["text"]


def test_no_drafts_but_fresh_stories_is_not_heartbeat(tg_env, monkeypatch):
    monkeypatch.setattr(tg.requests, "post", lambda *a, **k: (_ for _ in ()).throw(AssertionError("no HTTP when not quiet")))
    res = tg.tell_phones_about_new_drafts(
        [], quiet=False, stats={"total_polled": 268, "failed": 0}
    )
    assert res == {"sent": 0, "mode": "per_article", "reason": "no_drafts"}


def test_heartbeat_off_stays_silent(tg_env, monkeypatch):
    monkeypatch.setenv("TELEGRAM_HEARTBEAT", "false")
    monkeypatch.setattr(tg.requests, "post", lambda *a, **k: (_ for _ in ()).throw(AssertionError("no HTTP when heartbeat off")))
    assert tg.tell_phones_about_new_drafts([], quiet=True)["reason"] == "heartbeat_off"


def test_heartbeat_without_stats_or_unconfigured(tg_env, monkeypatch):
    calls = []
    monkeypatch.setattr(tg.requests, "post", _ok_post(calls))
    assert tg.tell_phones_about_new_drafts([], quiet=True)["reason"] == "heartbeat"
    assert "Sweep complete" in calls[0]["body"]["text"]
    monkeypatch.delenv("TELEGRAM_BOT_TOKEN")
    monkeypatch.setattr(tg.requests, "post", lambda *a, **k: (_ for _ in ()).throw(AssertionError("no HTTP when unconfigured")))
    assert tg.tell_phones_about_new_drafts([], quiet=True)["reason"] == "unconfigured"


def test_per_draft_sends_one_message_each_with_draft_text(tg_env, monkeypatch):
    calls = []
    monkeypatch.setattr(tg.requests, "post", _ok_post(calls))
    second = {**DRAFT, "draft_text": "OFFICIAL: Another draft for #SRH.\n\n[via @ESPNcricinfo]"}
    res = tg.tell_phones_about_new_drafts([DRAFT, second])
    assert res == {"sent": 2, "mode": "per_article", "reason": "ok"}
    assert len(calls) == 2
    body = calls[0]["body"]
    assert "Abhishek Sharma smashes fifty" in body["text"]
    assert DRAFT["draft_text"] in body["text"]
    assert "<pre>" in body["text"] and "</pre>" in body["text"]
    assert body["parse_mode"] == "HTML"
    assert body["link_preview_options"] == {"is_disabled": True}
    assert "link_preview_options" in body and "url" not in body["link_preview_options"]
    assert "reply_markup" not in body
    assert "https://example.com/story-1" not in body["text"]
    assert "https://example.com/story-1" not in calls[1]["body"]["text"]
    assert second["draft_text"] in calls[1]["body"]["text"]


def test_cap_collapses_overflow_into_digest(tg_env, monkeypatch):
    monkeypatch.setenv("TELEGRAM_MAX_ALERTS_PER_CYCLE", "2")
    calls = []
    monkeypatch.setattr(tg.requests, "post", _ok_post(calls))
    drafts = [
        {**DRAFT, "title": f"Draft {i}", "draft_text": f"Draft text {i}"}
        for i in range(5)
    ]
    res = tg.tell_phones_about_new_drafts(drafts)
    assert res["sent"] == 3  # 2 per-draft + 1 overflow digest
    assert len(calls) == 3
    overflow = calls[-1]["body"]["text"]
    assert "SRHXtra drafts" in overflow
    assert "Draft text 2" in overflow and "Draft text 4" in overflow
    assert "Draft text 0" not in overflow
    assert calls[-1]["body"]["link_preview_options"] == {"is_disabled": True}


def test_digest_mode_sends_single_summary(tg_env, monkeypatch):
    monkeypatch.setenv("TELEGRAM_MODE", "digest")
    calls = []
    monkeypatch.setattr(tg.requests, "post", _ok_post(calls))
    drafts = [
        {**DRAFT, "title": f"Draft {i}", "draft_text": f"Draft text {i}"}
        for i in range(4)
    ]
    res = tg.tell_phones_about_new_drafts(drafts)
    assert res == {"sent": 1, "mode": "digest", "reason": "ok"}
    assert len(calls) == 1
    text = calls[0]["body"]["text"]
    assert "SRHXtra drafts" in text
    for i in range(4):
        assert f"Draft text {i}" in text


def test_franchise_symbols():
    assert tg._team_symbol("Sunrisers Hyderabad") == "🟠"
    assert tg._team_symbol("Sunrisers Eastern Cape") == "🟢"
    assert tg._team_symbol("Sunrisers Leeds Men") == "🔵"
    assert tg._team_symbol("Sunrisers Leeds Women") == "🟣"
    assert tg._team_symbol("Something Else") == "🟠"


def test_draft_message_escapes_untrusted_title_and_text(tg_env, monkeypatch):
    calls = []
    monkeypatch.setattr(tg.requests, "post", _ok_post(calls))
    evil = {
        "id": 9,
        "title": '<script>alert("x")</script> Klaasen',
        "draft_text": '<b>Quote</b> & "break"\n[via @ESPNcricinfo]',
        "link": "https://example.com/evil",
    }
    tg.tell_phones_about_new_drafts([evil])
    body = calls[0]["body"]
    text = body["text"]
    assert "<script>" not in text and "&lt;script&gt;" in text
    assert '<b>Quote</b> & "break"' not in text
    assert "&lt;b&gt;Quote&lt;/b&gt; &amp; &quot;break&quot;" in text
    assert "https://example.com/evil" not in text
    assert "<pre>" in text and text.endswith("</pre>")
    assert body["parse_mode"] == "HTML"


def test_draft_message_fits_telegram_cap_even_with_hostile_input():
    hostile = {
        "title": '"' * 500 + "<" * 500,
        "draft_text": "&<>\"'" * 300,
    }
    message = tg.write_draft_message_for_phone(hostile)
    assert len(message) <= tg.PHONE_MAX_MESSAGE_CHARS
    assert message.startswith("✍️ <b>SRHXtra draft</b>")
    assert message.endswith("</pre>")
    assert message.count("<pre>") == 1 and message.count("</pre>") == 1


def test_digest_fits_telegram_cap_and_reports_overflow():
    drafts = [
        {"title": f"Draft {i} <b>", "draft_text": "&" * 300}
        for i in range(30)
    ]
    message = tg.write_drafts_digest_for_phone(drafts)
    assert len(message) <= tg.PHONE_MAX_MESSAGE_CHARS
    assert "more in the Drafts tab." in message
    assert "<b>" not in message.replace("<b>SRHXtra drafts</b>", "")


def test_send_failure_never_raises_or_logs_token(tg_env, monkeypatch):
    warnings = []
    monkeypatch.setattr(tg.problems_diary, "warning", lambda msg: warnings.append(msg))

    def _boom(*a, **k):
        raise TimeoutError("https://api.telegram.org/botSECRET/sendMessage timed out")

    monkeypatch.setattr(tg.requests, "post", _boom)
    assert tg.send_a_phone_message("hi") is False  # no raise, no secret leak
    res = tg.tell_phones_about_new_drafts([DRAFT])
    assert res == {"sent": 0, "mode": "per_article", "reason": "ok"}
    assert warnings and all("SECRET" not in w for w in warnings)
    assert any("TimeoutError" in w for w in warnings)


def test_api_error_returns_false_with_description(tg_env, monkeypatch):
    warnings = []
    monkeypatch.setattr(tg.problems_diary, "warning", lambda msg: warnings.append(msg))

    class _Resp:
        status_code = 400

        @staticmethod
        def json():
            return {"ok": False, "description": "Bad Request: chat not found"}

    monkeypatch.setattr(tg.requests, "post", lambda *a, **k: _Resp())
    assert tg.send_a_phone_message("hi") is False
    assert any("chat not found" in w for w in warnings)


def test_rss_result_backwards_compatible():
    legacy = _RssResult(3, ["Feed X"], 268)  # old 3-arg call style still works
    assert int(legacy) == 3 and legacy.new_articles == []
    assert legacy.inserted == 3 and legacy.failed_feeds == ["Feed X"]
    extended = _RssResult(1, [], 268, [DRAFT], [DRAFT])
    assert extended.new_articles == [DRAFT] and int(extended) == 1
    assert extended.fresh_stories == [DRAFT]


def test_ingest_no_longer_sends_story_link_alerts(tg_env, monkeypatch):
    """Ingest still records fresh stories once, but Telegram only receives drafts later."""
    from news_collectors import collect_news as rc

    monkeypatch.setattr(rc, "NEWS_WEBSITES", [{"name": "Fake", "url": "https://example.com/fake"}])
    monkeypatch.setattr(
        rc, "_poll_one_source",
        lambda fi: (fi, [{"title": "Shared story", "summary": "S", "link": "https://example.com/x"}], None),
    )
    monkeypatch.setattr(rc, "read_story_date_as_indian_time", lambda e: ("Oct 13, 2026 @ 10:00 AM IST", 1.0, 12345.0))
    monkeypatch.setattr(
        rc, "find_our_players_in_story",
        lambda t: [
            {"player_name": "Abhishek Sharma", "franchise": "Sunrisers Hyderabad"},
            {"player_name": "Ishan Kishan", "franchise": "Sunrisers Hyderabad"},
        ],
    )
    monkeypatch.setattr(rc, "save_story", lambda **k: 999)
    monkeypatch.setattr(rc, "leave_a_note", lambda *a, **k: None)
    monkeypatch.setattr(rc, "claim_phone_alert_once", lambda *a, **k: True)
    calls = []
    monkeypatch.setattr(tg.requests, "post", _ok_post(calls))
    res = rc.collect_fresh_stories()
    assert int(res) == 2  # both per-target rows stored
    assert len(res.new_articles) == 1  # candidate recorded once per unique story
    assert len(res.fresh_stories) == 1
    assert res.fresh_stories[0]["matched_targets"] == [
        {"player_name": "Abhishek Sharma", "franchise": "Sunrisers Hyderabad"},
        {"player_name": "Ishan Kishan", "franchise": "Sunrisers Hyderabad"},
    ]
    assert calls == []  # no article/story link DM during ingest
