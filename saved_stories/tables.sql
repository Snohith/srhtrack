-- @SRHXtra SQLite Multi-Table Schema (V3.7 with Numeric Epoch Timestamp)

CREATE TABLE IF NOT EXISTS players (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    country TEXT,
    franchise TEXT NOT NULL,
    role TEXT,
    captain INTEGER DEFAULT 0,
    last_updated DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS matches (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    team1 TEXT NOT NULL,
    team2 TEXT NOT NULL,
    status TEXT DEFAULT 'Scheduled',
    venue TEXT,
    start_time_ist TEXT NOT NULL,
    tournament TEXT NOT NULL,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS news (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    source TEXT NOT NULL,
    summary TEXT,
    link TEXT,
    published_at TEXT,
    pub_timestamp REAL DEFAULT 0.0,
    player_name TEXT,
    franchise TEXT,
    importance_score REAL DEFAULT 5.0,
    category TEXT DEFAULT 'General News'
);

CREATE TABLE IF NOT EXISTS tweets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    text TEXT NOT NULL,
    category TEXT NOT NULL,
    status TEXT DEFAULT 'Draft',
    player_name TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS images (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    player_name TEXT NOT NULL,
    template_name TEXT NOT NULL,
    filepath TEXT UNIQUE NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS notifications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    message TEXT NOT NULL,
    type TEXT DEFAULT 'INFO',
    is_read INTEGER DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS metadata (
    key   TEXT PRIMARY KEY NOT NULL,
    value TEXT NOT NULL,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ── Performance Indexes ──────────────────────────────────────────────────────
-- Without these, every news query is a full table scan. Critical at scale.
CREATE INDEX IF NOT EXISTS idx_news_pub_timestamp   ON news (pub_timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_news_player_ts       ON news (player_name, pub_timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_news_franchise        ON news (franchise);
CREATE INDEX IF NOT EXISTS idx_news_source           ON news (source);
CREATE INDEX IF NOT EXISTS idx_notifications_created ON notifications (created_at DESC);

-- Dedupe per tracked target, not globally per URL/title. One article can mention
-- several squad members and should be stored once for each matched player/team.
CREATE UNIQUE INDEX IF NOT EXISTS idx_news_link_target
    ON news (link, player_name, franchise)
    WHERE link IS NOT NULL;
CREATE UNIQUE INDEX IF NOT EXISTS idx_news_title_target
    ON news (title, player_name, franchise);

-- Alert memory: which stories already triggered a Telegram alert, per tracked
-- target. Google News re-stamps evergreen pages in place (same link, mutated
-- pubDate), and the 24h news purge above wipes the display row — without this
-- table every re-stamp would re-alert as "Fresh". Retention is 14 days, kept
-- deliberately longer than the 24h news display window.
CREATE TABLE IF NOT EXISTS alerted_stories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title_norm TEXT NOT NULL,
    player_name TEXT NOT NULL,
    franchise TEXT NOT NULL,
    first_seen_ts REAL NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
CREATE UNIQUE INDEX IF NOT EXISTS idx_alerted_stories_target
    ON alerted_stories (title_norm, player_name, franchise);

-- AI X drafts: one row per unique fresh story, keyed by normalized title.
-- The raw news table stays untouched; drafts live here with their own review
-- status (queued -> processing -> draft | skipped | rejected | failed,
-- then draft -> posted | discarded by the reviewer in the dashboard).
CREATE TABLE IF NOT EXISTS post_drafts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    story_key TEXT NOT NULL UNIQUE,
    source_title TEXT NOT NULL,
    source_name TEXT,
    source_link TEXT,
    source_summary TEXT,
    published_at TEXT,
    story_ts REAL NOT NULL DEFAULT 0,
    matched_targets TEXT,
    article_url TEXT,
    article_title TEXT,
    extraction_status TEXT NOT NULL DEFAULT 'pending',
    extraction_note TEXT,
    byline TEXT,
    angle_type TEXT,
    angle_summary TEXT,
    evidence_excerpt TEXT,
    draft_text TEXT,
    char_count INTEGER NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'queued',
    skip_reason TEXT,
    rejection_reason TEXT,
    error_message TEXT,
    attempts INTEGER NOT NULL DEFAULT 0,
    model TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    created_ts REAL NOT NULL DEFAULT 0,
    updated_ts REAL NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_post_drafts_status
    ON post_drafts (status, story_ts DESC, id ASC);
