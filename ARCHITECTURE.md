# Tracker — How Our Project Works

**One-sentence version:** Tracker reads cricket news from 268 RSS feeds, keeps only stories about our Sunrisers players, stores them with standard defaults, shows them in a web dashboard, and drafts review-only X posts with Gemini.

Live app: `https://srhtrack.streamlit.app/` — run locally with `streamlit run app.py`.

## The 4 teams we follow

| Team | League |
|---|---|
| Sunrisers Hyderabad | IPL (India) |
| Sunrisers Eastern Cape | SA20 (South Africa) |
| Sunrisers Leeds Men | The Hundred (England) |
| Sunrisers Leeds Women | The Hundred Women (England) |

The player list lives in `data/squadofsunrisers.xlsx` (~90 rows). Everything the app knows about "our players" comes from this file.

## The journey of one news story

```
268 RSS feeds
  → news_collectors/collect_news.py  (download each feed, retry if it fails)
  → our_teams/players.py           (is a Sunrisers player or team mentioned? if no, drop it)
  → saved_stories/sunrisers_news.db   (SQLite file — saved for 24 hours)
  → ai_writer/draft_pipeline.py   (one review-only X draft per fresh story)
  → app.py                    (Streamlit dashboard you see in the browser)
```

**Step by step:**

1. **Collect** — Every 15 minutes the app downloads all 268 feeds (ESPNcricinfo, Cricbuzz, BBC, Google News searches, regional papers, etc.). If a feed is dead, a Google News fallback tries to recover its stories.
2. **Filter** — Stories older than 24 hours are thrown away. Then each headline is checked: does it mention one of our players (full name like "Abhishek Sharma", or a nickname like "Klaasen", "Stubbs") or one of our 4 team names? Non-cricket lookalikes (NFL, MLB…) are rejected. No match = dropped.
3. **Store** — Matching stories are saved in SQLite with standard defaults. The same story can be saved once *per player it mentions* (so one article about Head *and* Klaasen appears under both), but never twice for the same player. Anything older than 24 hours is deleted automatically.
4. **Draft** — Each fresh story is queued once by normalized headline in `post_drafts`. The pipeline safely reads the linked article (public URLs only, JSON-LD/metadata fallbacks and modern Google News resolution, RSS title+summary fallback for paywalls/failures), asks Gemini for the strongest Sunrisers angle using a curated City Xtra pattern library, validates the text-only post (verbatim evidence and quotes, supported numbers/names/teams, 280-char cap, inline hashtag/terminal `[via @handle]`/neutral-tone/label rules) and stores it for review. Nothing is posted to X. Newly ready drafts are texted to Telegram (draft text only — no story links or link previews).
5. **Show** — The dashboard displays the newest stories first, with search, team filters, and a live timeline.

## The 4 dashboard tabs (`app.py`)

1. **Live Pulse** — hero story + news cards + 10-item timeline, with search.
2. **AI Drafts** — review-only X drafts: open on X with the draft prefilled, copy text, see status/angle/source/evidence, mark posted manually, discard one, or discard all ready drafts at once (discarded drafts stay restorable under Posted & discarded).
3. **Fixture Breakdown** — live Crex matchday (`news_collectors/find_matches.py`): schedule → Playing XI vs roster, LIVE first, finished removed.
4. **Squad Directory** — every player card, filterable by role, captain, coach, overseas, etc.

The page refreshes itself every 5 minutes; news data is cached for 60 seconds.

## Key files

| File | Job |
|---|---|
| `app.py` | The whole dashboard (UI + scheduling). |
| `news_collectors/collect_news.py` | The 268-feed list + download/filter pipeline. |
| `news_collectors/backup_news_finder.py` | Backup fetcher when a feed fails. |
| `our_teams/players.py` | Reads the Excel roster; matches names in headlines. |
| `our_teams/upcoming_matches.py` | Offline fixture fallback. |
| `news_collectors/find_matches.py` | Live Crex schedule → Playing XI vs roster fixture engine. |
| `our_teams/website_look.py` | Page styling + card layouts. |
| `saved_stories/story_storage.py` | Saves, finds and tidies stories (skips copies); draft queue + review status. |
| `saved_stories/tables.sql` | Table definitions (news, players, notifications, metadata, post_drafts). |
| `regular_checks/check_news.py` | Shared news cycle: check feeds, queue fresh stories, run a bounded draft batch, text ready drafts to Telegram. |
| `helpers/phone_alerts.py` | Best-effort Telegram delivery of ready draft text (per-draft/digest modes, quiet-cycle heartbeat, HTML-escaped, link previews off). |
| `ai_writer/article_reader.py` | Safe public-page reader: SSRF/redirect blocks, Google News resolution, RSS fallback. |
| `ai_writer/draft_style.py` | City Xtra house-style prompt for SRHXtra, X intent link builder, untrusted-data fencing and deterministic draft/grounding checks. |
| `ai_writer/city_xtra_style.py` | Curated City Xtra post-shape pattern library rendered into the drafting prompt. |
| `ai_writer/gemini_writer.py` | Gemini REST client, structured JSON parsing and one-shot repair. |
| `ai_writer/draft_pipeline.py` | Bounded draft worker with retry cooldowns and config-error pause. |
| `handy_tools/refresh_player_list.py` | Rebuilds the Excel roster (`make sync-squads`). |
| `tests/test_system.py` | 20 automated checks (`make test`). |

## Good to know

- **Tidies itself:** stories older than a day are recycled on every start; the player list is recopied from Excel.
- **Two Excel copies exist:** `data/squadofsunrisers.xlsx` (the real one) and a root-level backup. The sync script writes both.
- **Settings:** copy `.env.example` to `.env` to change where stories are kept or how often we check.
- **Tests never touch real data:** they use a temporary database.
- **Tech:** Python + Streamlit + SQLite + pandas. Install with `pip install -r requirements.txt`.

## Technical companion

This file is the plain-language overview. For the engineering spec (matching rules, schema details), see `docs/ARCHITECTURE.md`. For agent working rules, see `AGENTS.md`.
