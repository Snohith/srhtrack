# Sunrisers News Hub — all our teams in one friendly place

[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-blue.svg?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-Cloud-FF4B4B.svg?style=for-the-badge&logo=streamlit&logoColor=white)](https://srhtrack.streamlit.app/)
[![Live](https://img.shields.io/badge/Live-srhtrack.streamlit.app-orange.svg?style=for-the-badge)](https://srhtrack.streamlit.app/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](LICENSE)

Cricket news about our Sunrisers family, collected for fans — **Sunrisers Hyderabad (IPL)**, **Sunrisers Eastern Cape (SA20)**, **Sunrisers Leeds Men (The Hundred)**, and **Sunrisers Leeds Women (The Hundred)**.

Live: [https://srhtrack.streamlit.app/](https://srhtrack.streamlit.app/)

---

## 1. How it works (in plain words)

```
268 news websites → news_collectors/collect_news.py → our_teams/players.py (do we know them?)
    → saved stories file → app.py (the website you see)
```

1. **Check** — `try_to_download_one_website()` visits each website in `NEWS_WEBSITES` (waits a few seconds, tries twice). Stories older than 24 hours are recycled right away.
2. **Keep only ours** — `find_our_players_in_story()` keeps stories that mention one of our players (full name like "Abhishek Sharma", or a nickname like "Klaasen") or one of our 4 team names. American sports with similar words are ignored.
3. **Save** — `save_story()` files the story in our little database. The same story can be filed once *per player it mentions* (so one story about two players shows under both), but never twice for the same player. Stories older than 24 hours are tidied away when the app starts.
4. **Draft** — each fresh story is queued once. Gemini reads the linked article, picks the strongest Sunrisers angle and writes a text-only X post draft in City Xtra's house style for review in the Drafts tab. Nothing is posted automatically.
5. **Show** — `app.py` shows 4 friendly tabs: latest news, AI drafts, upcoming matches, and our squads. We check the news every 15 minutes; the page refreshes every 5 minutes.

---

## 2. Features

| Area | What you get |
|------|----------|
| Latest news | Big top story + story cards + 10-item timeline, newest first; tap to read the full story |
| AI X drafts | One text-only X post draft per fresh story, written by Gemini in City Xtra house style after reading the linked article; review, open on X with the draft prefilled, and mark posted or discard in the Drafts tab (nothing posts automatically) |
| Search | Search across headlines, summaries and player names (`search_stories`) |
| Team filter | Sidebar filter for all 4 teams; filters news and matches |
| Upcoming matches | Live match finder (`news_collectors/find_matches.py`): today → next 4 days, playing squads checked against our player list, live matches first (`our_teams/upcoming_matches.py` is the offline backup list) |
| Squad directory | Player cards grouped by team; filters for role, coach, captain, wicket-keeper, overseas; Owners section with business news and stock-exchange links |
| Tidying up | Stories kept for 24 hours (`throw_away_old_stories`); little notes tidied after 7 days |
| Diaries | `logs/news.log`, `logs/storage.log` plus problems diary via `helpers/log_books.py` |

---

## 3. Repository structure

```
sunrisers-news-hub/             # friendly names, Python >= 3.9
├── app.py                      # the website you see: 4 tabs, news checks, sidebar
├── data/squadofsunrisers.xlsx  # our player list: 87 rows, 4 teams
├── squadofsunrisers.xlsx       # backup copy at the top level
├── ai_writer/
│   ├── article_reader.py       # safe full-article reader (public URLs only, JSON-LD/metadata + RSS fallback)
│   ├── draft_style.py          # SRHXtra voice prompt + deterministic draft/grounding checks
│   ├── city_xtra_style.py      # curated City Xtra post-shape pattern library
│   ├── gemini_writer.py        # Gemini REST call + JSON parsing/repair
│   └── draft_pipeline.py       # bounded review-only draft queue worker
├── news_collectors/
│   ├── collect_news.py         # NEWS_WEBSITES (268 sites), check + keep-ours pipeline
│   ├── find_matches.py         # live match list → playing squads vs our players
│   └── backup_news_finder.py   # find_match_highlights() helper for when a site is down
├── our_teams/
│   ├── players.py              # reads the Excel list, finds our names in stories
│   ├── upcoming_matches.py     # backup match list (the Matches tab uses live data)
│   └── website_look.py         # colours + story and player cards
├── saved_stories/
│   ├── story_storage.py        # save, find, search and tidy stories
│   └── tables.sql              # tables: news, players, notes, saved facts, post_drafts
├── regular_checks/
│   └── check_news.py           # shared news cycle: poll feeds, queue/draft posts (no setup inside)
├── handy_tools/
│   └── refresh_player_list.py  # rebuild the Excel player list
├── helpers/
│   ├── log_books.py            # little diaries of what happened
│   └── dates_and_times.py      # read website dates → friendly Indian time
├── tests/
│   └── test_system.py          # checks: players, no copies, search, tables
├── .streamlit/config.toml      # port 8501, warm colours
├── requirements.txt
└── .env.example                # where to save stories, how often to check news
```

---

## 4. Quick start

```bash
git clone https://github.com/Snohith/srhtrack.git
cd srhtrack
pip install -r requirements.txt
streamlit run app.py
```

Open `http://localhost:8501`.

Makefile shortcuts:

```bash
make install      # pip install -r requirements.txt
make run          # streamlit run app.py
make test         # pytest tests/
make sync-squads  # python handy_tools/refresh_player_list.py
make clean        # remove bytecode / caches
```

Dependencies: `streamlit`, `feedparser`, `beautifulsoup4`, `requests`, `pandas`, `openpyxl`, `pillow`, `pytest`.

---

## 5. Configuration

| Variable | Default | Purpose |
|----------|---------|---------|
| `SUNRISERS_DB_PATH` | `saved_stories/sunrisers_news.db` | Where to keep saved stories (old `SRH_DB_PATH` still works; tests use a throwaway file) |
| `HOW_OFTEN_TO_CHECK_NEWS_SECS` | `900` | Seconds between news checks (old `AUTO_INGEST_INTERVAL_SECS` still works) |
| `STREAMLIT_SERVER_PORT` | `8501` | Local server port (see `.env.example`, `.streamlit/config.toml`) |
| `TELEGRAM_ENABLED` | `true` | Master switch for Telegram draft alerts |
| `TELEGRAM_BOT_TOKEN` | _(empty)_ | Bot token from `@BotFather` (empty = alerts off) |
| `TELEGRAM_CHAT_ID` | _(empty)_ | Target chat/channel id (empty = alerts off) |
| `TELEGRAM_MODE` | `per_article` | `per_article` (one message per draft; overflow → digest) or `digest` (one combined message/cycle) |
| `TELEGRAM_MAX_ALERTS_PER_CYCLE` | `10` | Cap for per-draft messages per cycle, 1–50 (overflow digest) |
| `TELEGRAM_HEARTBEAT` | `true` | `true` = DM on cycles with no fresh stories and no drafts too (~96/day when quiet); `false` = silent unless there are new drafts |
| `AI_DRAFTS_ENABLED` | `true` | Master switch for AI X-post drafts |
| `GEMINI_API_KEY` | _(empty)_ | Google Gemini API key (empty = stories queue but no drafts are generated) |
| `GEMINI_MODEL` | `gemini-3.5-flash-lite` | Gemini model used for drafting (higher free-tier daily quota) |
| `AI_MAX_DRAFTS_PER_CYCLE` | `3` | Max stories drafted per news cycle (1–10) |

Copy `.env.example` to `.env` to customize a deployment. Page auto-reload is fixed at 5 min (`app.py`, JS `setTimeout 300000`); news query cache TTL is 60s.

### Telegram alerts (new AI draft → phone)

Every news check (auto-refresh, tapping `Check for new stories`, `regular_checks/check_news.py`) can text your phone each newly ready AI X draft via `helpers/phone_alerts.py` — no extra installs needed. Story/article links and link previews are never sent: the message carries the draft text (plus the source headline for context, all HTML-escaped) so you can review or copy it straight from chat. Each story is drafted once by `post_drafts`, so a draft is only texted once. In `per_article` mode each draft gets its own message, with overflow collapsed into one digest; `digest` sends one combined message per check. On cycles with no fresh stories and no drafts, `TELEGRAM_HEARTBEAT=true` sends a short "sweep clean" DM. Texting is best-effort: if Telegram is down or not set up, news saving, drafting and the app carry on and the hiccup is written in `logs/problems.log` (your secret code is never written down).

1. Message `@BotFather` → `/newbot` → copy the token into `TELEGRAM_BOT_TOKEN`.
2. Message `@userinfobot` → copy the id into `TELEGRAM_CHAT_ID` (channel: add the bot as admin, use the `-100…` id).
3. `cp .env.example .env`, fill the two values, restart the app. Sidebar shows `🔔 Telegram draft alerts on` when live.

On Streamlit Community Cloud `.env` never deploys (gitignored) — put the same keys under the app's **Settings → Secrets** instead (TOML; quote the values):
```toml
TELEGRAM_ENABLED = "true"
TELEGRAM_BOT_TOKEN = "paste-from-BotFather"
TELEGRAM_CHAT_ID = "your-chat-id"
TELEGRAM_MODE = "per_article"
GEMINI_API_KEY = "paste-from-aistudio"
GEMINI_MODEL = "gemini-3.5-flash-lite"
```
The bot can only message you **after you tap START on it once** (Telegram rule — bots can't message first). No channel needed; draft alerts arrive as DMs from the bot itself.

### AI X drafts (review only)

Every fresh story is queued once by its normalized headline, even when it mentions several players. On the next news cycle `ai_writer/draft_pipeline.py` reads the linked article (public pages only, including JSON-LD/metadata extraction and modern Google News links; paywalls or blocked pages fall back to the RSS title and summary), asks Gemini for the strongest Sunrisers angle using the curated City Xtra pattern library in `ai_writer/city_xtra_style.py` (label-led opening, inline team hashtag, `[via @handle]` at the end of the post or as the final paragraph, neutral news tone, sparse terminal emoji) with Sunrisers facts and SRHXtra identity, checks the result (evidence and quotes must be verbatim from the source, numbers/names/teams must be supported by the material, max 280 characters, 0–2 hashtags and emoji, no trailing hashtag stacks, no links/markdown/article-card CTAs, no Manchester City/football terms, verified handles only), and stores a text-only draft. Nothing is posted to X and no X credentials are used.

1. Get a Google Gemini API key from <https://aistudio.google.com/apikey> and add it as `GEMINI_API_KEY` in `.env` (on Streamlit Community Cloud put it in **Settings → Secrets**).
2. Restart the app or worker. New stories queue automatically; up to `AI_MAX_DRAFTS_PER_CYCLE` are drafted per 15-minute cycle. Gemini 3.5 Flash-Lite runs with high thinking, a 10s connect / 90s read timeout, and a 16k output cap; transient 5xx/429/connection errors get one short retry in the request, and persistent transient failures (503/timeouts) stay queued for a later cycle with a 2-minute backoff without using up the story's 3 attempts. Other failures retry up to 3 times with a cooldown.
3. Open the **Drafts** tab. **Open on X** loads the draft into X's composer in a new tab (nothing posts until you press Post on X); copy it or mark it posted manually or discard it. Use **Discard all drafts** to move every ready draft to Discarded at once; discarded drafts stay restorable under **Posted & discarded**. Skipped (`no_relevant_angle`), rejected and failed drafts keep their reason visible; failed drafts can be put back in the queue with **Retry on next check**.

### Command bot (`/matches` live fixtures + `/refresh` on demand)

`phone_bot.py` long-polls your bot — no server, no dashboard. From chat:

- `/matches` — Crex fixtures with our players, LIVE first: team names, IST date + start time, our players grouped by franchise, venue + score link. Empty window? An honest "nothing live" card instead of silence.
- `/refresh` — sweep all 268 feeds now (new draft DMs + summary follow)
- `/status` — rows stored, players tracked, alert mode

Only your `TELEGRAM_CHAT_ID` can issue commands (strangers silently ignored); one sweep at a time; no buttons anywhere. Run with `python phone_bot.py` (or `make bot`) anywhere Python runs. Register the menu in BotFather once via `/setcommands`: `matches`, `refresh`, `status`, `start`, `help`.

### Nightly news check (texts you with zero tabs open)

The website only checks news while someone has it open. `.github/workflows/headless-ingest.yml` removes that limit: every 15 min a helper computer runs `handy_tools/nightly_news_job.py` (make tables + `do_one_news_check()`, which queues drafts, drafts a bounded batch and texts ready drafts). The saved `sunrisers_news.db` remembers each story key and its draft, so a story is never drafted or texted twice; overlapping runs cancel each other to keep it safe.

Setup: repo **Settings → Secrets and variables → Actions → New repository secret** — add `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` (values from your local `.env`). Add `GEMINI_API_KEY` as well if you want the headless job to generate AI drafts (otherwise stories queue silently and no draft DMs go out). Then trigger one manual run (**Actions → Headless Ingest → Run workflow**) and watch for the draft DMs. Note: the very first run has no cache, so it can draft up to `AI_MAX_DRAFTS_PER_CYCLE` stories (default 3) and send up to that many draft DMs, capped by `TELEGRAM_MAX_ALERTS_PER_CYCLE`.

### Keeping the app awake on Community Cloud

The free tier sleeps apps after ~12h with no visit or commit. `.github/workflows/keep-awake.yml` pushes a scheduled empty commit every 10h to reset that timer (the officially documented method — plain URL pingers no longer reliably count). After merging, wake the app once manually via `Yes, get this app back up!`, then the schedule holds it. Use `Actions → Keep Streamlit Awake → Run workflow` for an on-demand ping.

---

## 6. Source coverage (268 configured feeds & resilient scraper fallback)

Listed in `news_collectors/collect_news.py` (`NEWS_WEBSITES`; older names like `CRICKET_SOURCES` still work).

| Group | Count | Outlets |
|-------|------:|---------|
| Global / specialist | 11 | ESPNcricinfo England, Australia, South Africa, India, Sri Lanka; Cricbuzz; CricTracker; Sportskeeda; OneCricket; Cricket Addictor; Cricket Times |
| SRH / India regional | 24 | Google News SRH + Telangana Today, Siasat, Munsif, Namasthe Telangana, V6 Velugu, NTV Telugu, Sakshi, JioCinema/Sports18, Sportstar, Hindu, NDTV, TOI, HT, Indian Express, News18, Deccan Chronicle + Business Standard, LiveMint, Zee News, RevSportz, InsideSport, KhelNow, ABP Live mirrors |
| SEC / SA20 | 3 | Google News SEC, Google News SA20 League, SA Cricket Mag |
| Leeds Men / The Hundred | 10 | Google News Leeds Men + The Hundred, BBC, Sky, Yorkshire CCC, Guardian, Independent, Daily Mail, Evening Standard, TalkSPORT |
| Leeds Women / Women's | 3 | Google News Leeds Women + Women's Cricket World, Female Cricket |
| Premium editorial | 1 | Wisden Cricket |
| Official league/board/franchise channels | 7 | Google News mirrors: IPL, SRH, BCCI, SA20, SEC, The Hundred, ECB official sites |
| Women's game depth | 1 | Google News England Women's Cricket |
| Ownership / business / leadership | 4 | Economic Times Cricket + Sun TV Network, Kavya Maran, Leeds Business mirrors |
| Australia & international | 2 | ABC News Australia Sport, SMH Sport |
| ESPNcricinfo feed expansion | 18 | ESPNcricinfo Feeds 4, 5, 7, 9, 11, 15, 17, 19, 20, 25, 27–30, 33, 35, 37, 40 |
| League & domestic topics | 15 | Google News mirrors: SA20 Betway, CSA 4-Day, CSA T20, The Hundred Exact, County Championship, Vitality Blast, BBL, WBBL, CPL, PSL, ILT20, MLC, Duleep Trophy, IPL-wide, WPL |
| Country topics | 10 | Google News mirrors: New Zealand, Pakistan, Bangladesh, Zimbabwe, Ireland, Scotland, Netherlands, Nepal, UAE, Afghanistan |
| Franchise exact-phrase mirrors | 4 | Google News: SRH Exact, SEC Exact, Leeds Men Superchargers, Leeds Women Superchargers |
| Site-restricted mirrors | 4 | Google News: ICC, Yorkshire CCC, ESPNcricinfo, Cricbuzz site searches |
| Player & coach topics | 12 | Google News: Abhishek, Cummins, Klaasen, Markram, Jansen, Brook, Stubbs, Ishan, Deepti, Litchfield, Coaches, Leeds Women Stars (filtered by roster matcher downstream) |
| Ownership / business expansion | 6 | Google News: Sun TV Exact, Kavya Maran Exact, Sun Group, Sunrisers Valuation, IPL Valuation, Yorkshire Investment |
| Women's game expansion | 4 | Google News: Global, England Women, India Women, WPL Auction |
| Aggregators & community | 1 | Reddit r/Cricket (real post dates; Bing mirrors removed — they re-surface evergreen pages with fresh timestamps) |
| UK & SA direct feeds | 5 | BBC The Hundred, Sky 12040, Yorkshire Post, The Citizen SA, CricToday |
| Business direct feeds | 4 | LiveMint Markets, Hindu BusinessLine, ET Top Stories, Business Today |
| Telugu regional depth | 4 | Telangana Today General, Vaartha, Hans India, GreatAndhra |
| Overseas depth (non-India) | 14 | SA: Daily Maverick, IOL, News24 + SuperSport mirrors; AUS: Cricket Australia + Fox mirrors; NZ: Stuff + Herald mirror; SL: ThePapare, AdaDerana; PK: Dawn Sport; BD: Daily Star mirror; SCO: Scotsman mirror; UK: Cricketer mirror |
| National teams & overseas press | 12 | SABC Sport, Tribune PK Sport; national-team mirrors: England, Australia, Proteas, Black Caps, Pakistan, Bangladesh, Sri Lanka, Scotland; Dhaka Tribune + Daily Mirror LK mirrors |
| SA depth + women's weight | 9 | HeraldLive; Proteas Women, SA domestic, ICC Women, England domestic, WBBL/Ashes, India Women stars, Hundred Women clubs, WPL stars mirrors |
| Ownership filings & leadership | 5 | Google News: BSE filings, Moneycontrol, Kavya Maran Statements, Sun Group filings, Leeds Companies House |
| Deep-scan round 1 — community & direct feeds | 8 | Reddit r/SunrisersHyderabad, r/ipl, r/CricketAus; The Age Sport; ESPNcricinfo All Stories (feed 0); Firstpost; Zee direct; Telegraph UK |
| Deep-scan round 1 — league market mirrors | 10 | Google News: IPL retention/mini-auction, trade window, Impact Player rule, Livingstone, Harshal Patel, T Natarajan, SRH factory kids, Malinga, SRH release list, CA workload |
| Deep-scan round 2 — insider bylines | 13 | Google News: Brettig, Lalor, McGlashan, Gollapudi, Monga, Kishore, Sundaresan, Malhotra, Shriniwas Rao, Lokapally, Karhadkar, Muthu, Purohit |
| Deep-scan round 2 — full-squad player feeds | 16 | Google News: Travis Head, Nitish Kumar Reddy, Unadkat, Kamindu Mendis, Carse, Jack Edwards, Smaran, Aniket Verma, Shivang Kumar, Harsh Dubey, Baartman, Hermann, Adil Rashid, Yuvraj, Gambhir, Kalanithi Maran |
| Deep-scan round 2 — league mechanics & market | 3 | Google News: BCCI governing council, IPL auction Goa logistics, Hardik Pandya trade |
| Deep-scan round 2 — wires & agencies | 6 | Google News: ANI, IANS, PTI, UNI, Rediff; The Bridge |
| Deep-scan round 2 — Telugu & regional | 4 | Google News (te): Eenadu, TV9 Telugu, Telugu Oneindia, Andhra Jyothy |
| Deep-scan round 2 — overseas plus | 2 | Google News: Sport24 SA cricket, Yorkshire Evening Post cricket |
| Deep-scan round 2 — YouTube channels | 13 | SRH, IPL, Cricbuzz, Sky Sports, The Hundred, Star Sports, Betway SA20, Fox Cricket, BBC Sport, cricket.com.au, Wisden, ICC, Ashwin Ravi (identity-verified channel IDs) |

### Resilient scraper & dead source recovery engine

- **Dead feeds removed / upgraded:** Removed dead domain `CricketCountry` (NXDOMAIN) and replaced with `SA Cricket Mag`. Replaced broken `Deccan Chronicle`, paywalled `Telegraph UK`, and blocked `Zee News` with high-yield Google News site-search mirrors. Replaced `NDTV` with active FeedBurner XML feed.
- **Deep-scan additions (Oct 2026):** +75 lanes (bylines, full-squad player feeds, wires, Telugu, YouTube channels, league market). A few are browser-only for scripted pollers (Reddit 429; Firstpost / Zee direct 403; Telegraph UK 402) — they stay listed, fail gracefully, and the resilient fallback recovers what it can.
- **Resilient fallback scraper:** `news_collectors/collect_news.py` integrates `news_collectors/backup_news_finder.py`. If any feed endpoint experiences HTTP errors, SSL failures, or returns 0 items, the collector automatically invokes `scrape_google_news_topic()` to recover articles seamlessly with 0% data loss.
- **4-Franchise Scaling:** Balanced coverage across all 4 Sunrisers teams (SRH, SEC, Leeds Men, Leeds Women) with dedicated intelligence channels and complete single-name alias patterns in `our_teams/players.py`.

---

## 7. Verification

```bash
pytest tests/          # or: make test
```

`tests/test_system.py` checks: player list vs Excel, skipping copies, one story filed under several players, search, counts, friendly defaults, finding players and teams (nicknames included), diary files, website list, no-copy rules in tables, and that the regular checker never rebuilds the whole box (`check_news.py` must not call `set_up_story_box()`). `tests/test_ai_writer.py` covers the safe article reader (SSRF/redirect blocks, Google News links, paywall/RSS fallback), Gemini request/response parsing, draft validation rules, queue dedupe/retry limits and the shared news cycle wiring.

---

## 8. License

MIT — see [`LICENSE`](LICENSE). Maintained by [Chiluveru Snohith](https://github.com/Snohith).
