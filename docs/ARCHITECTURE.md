# 🏗️ How the Sunrisers news hub fits together (plain words)

This is the friendly companion to ARCHITECTURE.md. Same building, just with the doors open: where news comes in, how we keep only our players, where stories sleep, and what you see.

---

## 1. High-Level System Architecture

```mermaid
graph TD
    A[268 cricket news websites] -->|headlines| B[news collectors: collect_news.py]
    B -->|do we know them?| C[our_teams/players.py: our player list]
    C -->|our players + nicknames| E[(saved_stories/sunrisers_news.db: story box)]
    
    F[data/squadofsunrisers.xlsx] -->|copied at start| C
    F -->|fill the player shelf| E
    
    E -->|newest first| G[app.py: Sunrisers news hub]
    E -->|fresh stories| K[ai_writer: safe article reader → Gemini draft → checks]
    K -->|review-only drafts| E
    H[our_teams/upcoming_matches.py: backup match list] -->|Indian time| G
    
    
    G -->|Interactive UI| J[End User Browser / Streamlit Cloud]
```

---

## 2. Core Subsystems

### A. Our player list (`our_teams/players.py`)
- **Player list**: our teams live in `data/squadofsunrisers.xlsx` (backup copy at the top level).
- **Strict Word-Boundary Matching**: Uses `r'\b' + re.escape(name) + r'\b'` to ensure surnames (e.g. *Hussain*) never trigger false positives for players with identical last names (*Sakib Hussain*).
- **Disambiguation & Aliases**: Dedicated alias dictionary for single-name headlines (`Klaasen`, `Cummins`, `Head`, `Stubbs`), multi-spelling names (`Dilshan Madhushanka`), and nicknames (`Mitch Marsh`, `Matty Revis`).
- **False-Positive Guardrails**: Blocks non-cricket American sports articles (`padres trade`, `cooper kupp`, `nfl`, `mlb`).

### B. News checker (`news_collectors/collect_news.py`)

- **Website visits**: every site in `NEWS_WEBSITES` is visited with a retry; a down site falls back to a Google News search.
- **Fresh only**: stories older than 24 hours are recycled right away.
- **No per-article scoring**: matched articles are stored with database defaults (`importance_score=5.0`, `category='General News'`).
- **Little notes**: one friendly note per saved story + player.

### C. Story box (`saved_stories/story_storage.py`)
- **A small filing box**: one SQLite file, opened and closed tidily every time.
- **Skipping copies (one copy per player)**:
  ```sql
  CREATE UNIQUE INDEX idx_news_link_target ON news (link, player_name, franchise) WHERE link IS NOT NULL;
  CREATE UNIQUE INDEX idx_news_title_target ON news (title, player_name, franchise);
  ```
  In plain words: one story about two players is filed under both names, but never twice under the same name.
- **Newest first**: each story carries its exact moment as a number, so sorting is simple.
- **Tidying**: stories older than 24 hours are recycled (`throw_away_old_stories()`).
- **Draft queue (`post_drafts`)**: one row per normalized story key, separate from the raw `news` table. States: `queued → processing → draft | skipped | rejected | failed`, then reviewer `posted | discarded`. Queued rows are bounded (newest 100, waiting max 36h); attempts capped at 3 with a 15-minute cooldown; transient Gemini outages return a row to `queued` with a 2-minute backoff without spending an attempt; failed rows can be requeued from the Drafts tab; old non-active rows purged after 30 days.

### D. AI draft pipeline (`ai_writer/`)
- **Article reader**: resolves direct and Google News links, fetches public http/https pages only (private/loopback/link-local IPs blocked, redirects re-validated per hop, timeouts/response size capped, no cookies/proxy env), extracts main text/metadata/handles, and falls back to RSS title+summary on paywall or extraction failure. The full article body is never stored.
- **Gemini writer**: one `generateContent` request per story with JSON output mode, Gemini 3.5 Flash-Lite with high thinking, a 16k output cap, 10s/90s connect/read timeouts, one bounded jittered retry for transient 5xx/429/connection errors, untrusted-data fences around article text, a City Xtra house-style prompt using SRH facts/identity (label-led, inline team hashtag, `[via @handle]` final paragraph, neutral tone), and at most one repair retry. All model output is validated deterministically before storage.
- **Validation**: 280-char cap, 0–2 hashtags and emoji, no trailing hashtag stacks, `[via @handle]` only as the final paragraph, neutral news tone (no fan voice), no links/markdown/article CTAs, banned non-SRH terms, verified handles only, labels only when justified, and `evidence_excerpt` must appear verbatim in the source material. No SRH angle → `skipped` (`no_relevant_angle`), never regenerated.
- **No publishing**: drafts are text-only and review-only; no X API calls or credentials exist in the pipeline. The Drafts tab builds an `x.com/intent/post?text=...` link so the reviewer can open X's composer prefilled and press Post manually.

---

## 3. UI Presentation Layer (`app.py` & `our_teams/website_look.py`)

- **Look**: warm daylight colours with big readable type.
- **4 friendly tabs**:
  1. **📡 Latest news**: big top story, story cards, little timeline.
  2. **✍️ Drafts**: review queue with status, angle, source, evidence, copyable draft text, an **Open on X** prefilled-composer link, manual posted/discarded marks, and a requeue button for failed drafts.
  3. **📋 Matches**: live match list → playing squads checked against our players; live first, finished gone; links and TV guides.
  4. **👥 Our squads**: every player card, team by team, with role, country flag, coach and captain marks.
