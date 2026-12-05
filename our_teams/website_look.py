"""
SRHXtra — premium editorial theme and dynamic matchday status engine.

Design system: warm neutral surfaces, one Sunrisers orange accent, a
4px/8px spacing scale, 12–16px radii, and Inter with a clear type scale.
Live status is derived from the fixture start time (4-hour live window).
"""
import html as html_lib
import urllib.parse
import time
from datetime import datetime
from helpers.dates_and_times import what_time_is_it_in_india_now
def read_match_date_and_time(item):
    """Parses fixture date_str and time into an IST naive datetime object."""
    d_str = str(item.get("date_str", "")).replace(" 0", " ").strip()
    t_str = str(item.get("time", "12:00 PM IST")).replace(" IST", "").strip()
    full_str = f"{d_str} {t_str}"
    try:
        return datetime.strptime(full_str, "%B %d, %Y %I:%M %p")
    except Exception:
        try:
            return datetime.strptime(d_str, "%B %d, %Y")
        except Exception:
            return None
def is_match_live_now_or_later(item):
    """
    Determines match status dynamically:
      - 'LIVE': Start time has passed but match is within 4-hour window (0 <= elapsed < 4h)
      - 'UPCOMING': Match start time is in the future
      - 'COMPLETED': Match start time was more than 4 hours ago
    """
    dt = read_match_date_and_time(item)
    if not dt:
        return "UPCOMING"
    now = what_time_is_it_in_india_now().replace(tzinfo=None)
    diff_secs = (now - dt).total_seconds()
    if 0 <= diff_secs < 14400:  
        return "LIVE"
    elif diff_secs < 0:
        return "UPCOMING"
    else:
        return "COMPLETED"
def get_website_style():
    return """
<style>

    /* ── Tokens ────────────────────────────────────────────────────────────
       Ported from Glisse's light theme (LG token set) and re-keyed to SRH. */
    @import url('https://fonts.googleapis.com/css2?family=Geist:wght@400;450;500;550;600;650&family=Geist+Mono:wght@400;500;600&display=swap');
    :root {
        --sr-ink: #0A0A0A;
        --sr-body: #2E2E33;
        --sr-muted: #6B6B70;
        --sr-faint: #8E8E93;
        --sr-line: rgba(10, 10, 10, 0.08);
        --sr-line-soft: rgba(10, 10, 10, 0.05);
        --sr-accent: #F26522;
        --sr-accent-ink: #B93F06;
        --sr-accent-soft: rgba(242, 101, 34, 0.10);
        --sr-green: #1E8E4A;
        --sr-green-soft: rgba(30, 142, 74, 0.10);
        --sr-red: #E02D24;
        --sr-red-soft: rgba(224, 45, 36, 0.09);
        --sr-amber: #8A5A00;
        --sr-amber-soft: rgba(247, 190, 60, 0.16);

        /* Glisse surface stack */
        --glass: rgba(255, 255, 255, 0.60);
        --glass-strong: rgba(255, 255, 255, 0.76);
        --glass-line: rgba(10, 10, 10, 0.075);
        --field: rgba(252, 252, 252, 0.50);
        --field-active: rgba(236, 236, 240, 0.80);
        --track: rgba(118, 118, 128, 0.12);
        --thumb: #FFFFFF;
        --rim-top: rgba(255, 255, 255, 0.85);

        --r-xs: 8px;
        --r-sm: 12px;
        --r: 16px;
        --r-lg: 20px;
        --r-xl: 24px;
        --pill: 999px;

        --shadow-card: 0 1px 2px rgba(10, 10, 10, 0.04), 0 12px 32px -20px rgba(10, 10, 10, 0.30);
        --shadow-lift: 0 2px 4px rgba(10, 10, 10, 0.05), 0 22px 48px -24px rgba(10, 10, 10, 0.38);
        --shadow-window: 0 1px 2px rgba(0, 0, 0, 0.30), 0 40px 120px -40px rgba(0, 0, 0, 0.60);

        --ease: cubic-bezier(0.25, 0.1, 0.25, 1);
        --ease-spring: cubic-bezier(0.2, 0.9, 0.2, 1);

        --sans: 'Geist', -apple-system, BlinkMacSystemFont, "SF Pro Text", "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
        --mono: 'Geist Mono', ui-monospace, "SF Mono", Menlo, monospace;
        --glass-blur: blur(16px) saturate(1.95) brightness(1);
    }

    /* ── Wallpaper: what the glass has to refract ───────────────────────── */
    html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stSidebar"],
    button, input, textarea, select, [data-testid="stMarkdownContainer"] {
        font-family: var(--sans) !important;
    }
    body {
        background: #F4F0F7 !important;
    }
    /* Fixed paint layer: backdrop-filter can frost this, unlike a fixed background-image. */
    body::before {
        content: '';
        position: fixed;
        inset: 0;
        z-index: 0;
        pointer-events: none;
        background-color: #F4F0F7;
        background-image:
            url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='160' height='160'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='3' stitchTiles='stitch'/><feColorMatrix type='saturate' values='0'/></filter><rect width='160' height='160' filter='url(%23n)' opacity='.45'/></svg>"),
            radial-gradient(58rem 44rem at -6% -10%, #FF7A18 0%, rgba(255, 122, 24, 0) 58%),
            radial-gradient(52rem 38rem at 104% -6%, #FF2D6F 0%, rgba(255, 45, 111, 0) 56%),
            radial-gradient(66rem 50rem at 58% 112%, #6D4AFF 0%, rgba(109, 74, 255, 0) 62%),
            radial-gradient(16rem 16rem at 76% 16%, rgba(255, 255, 255, 0.85), rgba(255, 255, 255, 0) 62%),
            radial-gradient(11rem 11rem at 92% 44%, rgba(255, 214, 160, 0.85), rgba(255, 214, 160, 0) 62%),
            radial-gradient(13rem 13rem at 14% 78%, rgba(255, 255, 255, 0.55), rgba(255, 255, 255, 0) 64%),
            radial-gradient(9rem 9rem at 64% 96%, rgba(186, 168, 255, 0.8), rgba(186, 168, 255, 0) 64%),
            linear-gradient(160deg, #FBE9DC 0%, #F7E6F0 52%, #EDE8FA 100%);
        background-size: 160px 160px, auto, auto, auto, auto, auto, auto, auto, auto;
        background-repeat: repeat, no-repeat, no-repeat, no-repeat, no-repeat, no-repeat, no-repeat, no-repeat;
        background-blend-mode: soft-light, normal, normal, normal, normal, normal, normal, normal;
    }
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
        background: transparent !important;
        color: var(--sr-ink) !important;
        position: relative;
        z-index: 1;
    }
    ::selection { background: rgba(242, 101, 34, 0.22); }
    :focus-visible { outline: 2px solid var(--sr-accent); outline-offset: 2px; }

    /* ── The app window ─────────────────────────────────────────────────── */
    .block-container {
        position: relative;
        max-width: 68rem;
        margin: 1.25rem auto 2.5rem;
        padding: 2rem 2rem 3rem;
        background-color: rgba(255, 255, 255, 0.42);
        background-image: linear-gradient(122deg, rgba(255, 255, 255, 0.45), rgba(255, 255, 255, 0) 42%);
        -webkit-backdrop-filter: blur(44px) saturate(200%) brightness(1.04);
        backdrop-filter: blur(44px) saturate(200%) brightness(1.04);
        border-radius: var(--r-xl);
        box-shadow:
            inset 0 1px 0 rgba(255, 255, 255, 0.95),
            inset 0 -1px 0 rgba(255, 255, 255, 0.28),
            inset 0 0 0 1px rgba(255, 255, 255, 0.38),
            inset 0 0 40px rgba(255, 255, 255, 0.16),
            0 0 0 1px rgba(10, 10, 10, 0.12),
            var(--shadow-window);
    }
    .block-container::before,
    .hero-fixture-card::before {
        content: '';
        position: absolute;
        inset: 0;
        z-index: 2;
        border-radius: inherit;
        corner-shape: inherit;
        padding: 1.4px;
        pointer-events: none;
        background: linear-gradient(145deg,
            rgba(255, 255, 255, 0.95) 0%,
            rgba(255, 255, 255, 0.10) 22%,
            rgba(255, 255, 255, 0) 46%,
            rgba(255, 255, 255, 0.08) 68%,
            rgba(255, 186, 140, 0.45) 84%,
            rgba(186, 196, 255, 0.55) 100%);
        -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
        -webkit-mask-composite: xor;
        mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
        mask-composite: exclude;
    }
    * { scrollbar-width: thin; scrollbar-color: rgba(10, 10, 10, 0.22) transparent; }
    [data-testid="stMain"]::-webkit-scrollbar,
    [data-testid="stSidebarContent"]::-webkit-scrollbar { width: 10px; height: 10px; }
    [data-testid="stMain"]::-webkit-scrollbar-track,
    [data-testid="stSidebarContent"]::-webkit-scrollbar-track { background: transparent; }
    [data-testid="stMain"]::-webkit-scrollbar-thumb,
    [data-testid="stSidebarContent"]::-webkit-scrollbar-thumb {
        background: rgba(10, 10, 10, 0.18);
        border: 3px solid transparent;
        background-clip: content-box;
        border-radius: var(--pill);
    }
    #MainMenu, [data-testid="stAppDeployButton"], [data-testid="stStatusWidget"] { display: none !important; }
    header[data-testid="stHeader"] { background: transparent !important; }
    [data-testid="stDecoration"] { display: none !important; }
    [data-testid="stToolbar"] { display: none !important; }
    [data-testid="stSidebarCollapseButton"] button {
        background: rgba(255, 255, 255, 0.55) !important;
        border: 1px solid var(--glass-line) !important;
        border-radius: var(--pill) !important;
        color: var(--sr-muted) !important;
        box-shadow: 0 1px 2px rgba(10, 10, 10, 0.06) !important;
    }

    /* ── Sidebar: floating glass inset ──────────────────────────────────── */
    section[data-testid="stSidebar"] {
        background: transparent !important;
        padding: 12px !important;
    }
    [data-testid="stSidebarContent"] {
        height: 100%;
        background: rgba(255, 255, 255, 0.36);
        -webkit-backdrop-filter: var(--glass-blur);
        backdrop-filter: var(--glass-blur);
        border-radius: var(--r-lg);
        box-shadow:
            inset 0 1px 0 var(--rim-top),
            inset 0 0 0 1px rgba(255, 255, 255, 0.35),
            0 0 0 1px rgba(10, 10, 10, 0.09),
            var(--shadow-card);
        overflow: hidden auto;
    }
    section[data-testid="stSidebar"] [data-testid="stSidebarHeader"] { padding: 1.1rem 1.15rem 0.25rem !important; }
    section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] { padding: 0.5rem 1.15rem 1.5rem !important; }
    section[data-testid="stSidebar"] .stMarkdown,
    section[data-testid="stSidebar"] .stMarkdown p,
    section[data-testid="stSidebar"] .stMarkdown div,
    section[data-testid="stSidebar"] .stCaption,
    section[data-testid="stSidebar"] .stCaption p { color: var(--sr-body) !important; }
    section[data-testid="stSidebar"] .stCaption,
    section[data-testid="stSidebar"] .stCaption p {
        font-size: 0.75rem !important;
        line-height: 1.5 !important;
        color: var(--sr-muted) !important;
    }
    section[data-testid="stSidebar"] hr {
        margin: 1.1rem 0 !important;
        border: none !important;
        border-top: 1px solid var(--sr-line) !important;
    }
    section[data-testid="stSidebar"] code {
        background: rgba(255, 255, 255, 0.55) !important;
        border: 1px solid var(--glass-line) !important;
        color: var(--sr-muted) !important;
        border-radius: var(--pill) !important;
        padding: 1px 7px !important;
        font-family: var(--sans) !important;
        font-size: 0.6875rem !important;
    }
    section[data-testid="stSidebar"] details {
        border: 1px solid var(--glass-line) !important;
        border-radius: var(--r-sm) !important;
        background: rgba(255, 255, 255, 0.45) !important;
    }
    section[data-testid="stSidebar"] details summary {
        padding: 0.6rem 0.85rem !important;
        font-size: 0.8125rem !important;
        font-weight: 500 !important;
        color: var(--sr-ink) !important;
    }
    section[data-testid="stSidebar"] details summary:hover { color: var(--sr-accent-ink) !important; }

    .srh-side-brand {
        display: flex;
        align-items: center;
        gap: 0.6rem;
        font-size: 1.0625rem;
        font-weight: 600;
        letter-spacing: -0.03em;
        color: var(--sr-ink) !important;
        line-height: 1;
    }
    .srh-brand-mark {
        width: 30px;
        height: 30px;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        border-radius: 9px;
        background: linear-gradient(150deg, #FF9A57, #F26522 45%, #C2410C);
        color: #FFFFFF;
        font-size: 0.8125rem;
        font-weight: 650;
        letter-spacing: -0.04em;
        flex-shrink: 0;
        box-shadow:
            inset 0 1px 0 rgba(255, 255, 255, 0.55),
            inset 0 -1px 0 rgba(0, 0, 0, 0.18),
            0 2px 6px -2px rgba(194, 65, 12, 0.6);
    }
    .srh-side-tagline { color: var(--sr-muted) !important; font-size: 0.75rem; margin-top: 0.35rem; }
    .srh-side-label {
        display: block;
        font-size: 0.6875rem;
        font-weight: 500;
        color: var(--sr-muted) !important;
    }
    .srh-side-meta { display: grid; gap: 0.8rem; }
    .srh-side-meta-row { display: flex; flex-direction: column; gap: 0.1rem; }
    .srh-side-value { color: var(--sr-ink); font-size: 0.875rem; font-weight: 550; line-height: 1.4; }

    /* ── Masthead ───────────────────────────────────────────────────────── */
    .srh-masthead-kicker {
        display: inline-flex;
        align-items: center;
        gap: 0.5rem;
        padding: 0.34rem 0.7rem;
        margin-bottom: 1.15rem;
        border-radius: var(--pill);
        background: rgba(255, 255, 255, 0.55);
        box-shadow:
            inset 0 1px 0 var(--rim-top),
            inset 0 0 0 1px rgba(255, 255, 255, 0.3),
            0 0 0 1px var(--glass-line),
            0 1px 2px rgba(10, 10, 10, 0.05);
        -webkit-backdrop-filter: blur(12px) saturate(1.8);
        backdrop-filter: blur(12px) saturate(1.8);
        font-size: 0.75rem;
        font-weight: 500;
        color: var(--sr-muted);
    }
    .srh-masthead-kicker::before {
        content: '';
        width: 6px;
        height: 6px;
        border-radius: 50%;
        background: var(--sr-accent);
        box-shadow: 0 0 0 3px rgba(242, 101, 34, 0.16);
        flex-shrink: 0;
    }
    .srh-brand-header {
        display: flex;
        justify-content: space-between;
        align-items: flex-end;
        gap: 1.5rem;
        flex-wrap: wrap;
        padding-bottom: 1.25rem;
    }
    h1.srh-brand-title {
        font-size: clamp(2.5rem, 1.9rem + 2.2vw, 3.5rem);
        font-weight: 600;
        letter-spacing: -0.05em;
        line-height: 1.02;
        color: var(--sr-ink);
        margin: 0;
        max-width: 20ch;
    }
    .srh-brand-title .highlight {
        background: linear-gradient(100deg, #F26522, #E02D24);
        -webkit-background-clip: text;
        background-clip: text;
        -webkit-text-fill-color: transparent;
        color: var(--sr-accent);
    }
    .srh-brand-subtitle {
        color: var(--sr-muted);
        font-size: 1.0625rem;
        line-height: 1.55;
        margin: 0.9rem 0 0;
        max-width: 56ch;
    }
    .srh-live-badge {
        display: inline-flex;
        align-items: center;
        gap: 0.5rem;
        padding: 0.42rem 0.8rem;
        border-radius: var(--pill);
        background: rgba(255, 255, 255, 0.5);
        -webkit-backdrop-filter: blur(14px) saturate(1.8);
        backdrop-filter: blur(14px) saturate(1.8);
        box-shadow:
            inset 0 1px 0 var(--rim-top),
            0 0 0 1px var(--glass-line),
            0 1px 2px rgba(10, 10, 10, 0.05);
        color: var(--sr-muted);
        font-size: 0.75rem;
        font-weight: 500;
        white-space: nowrap;
    }
    .srh-live-badge strong { color: var(--sr-ink); font-weight: 600; }
    .srh-section-title {
        font-size: 1.1875rem;
        font-weight: 600;
        letter-spacing: -0.025em;
        color: var(--sr-ink);
        margin: 0 0 0.2rem;
    }
    .srh-section-sub {
        color: var(--sr-muted);
        font-size: 0.9375rem;
        line-height: 1.55;
        margin: 0 0 1rem;
        max-width: 70ch;
    }
    .srh-section-sub a {
        color: var(--sr-accent-ink) !important;
        font-weight: 500;
        text-decoration: underline;
        text-underline-offset: 2px;
    }
    .srh-section-sub a:hover { color: var(--sr-accent) !important; }
    .srh-date-group {
        display: flex;
        align-items: center;
        gap: 0.75rem;
        font-size: 0.75rem;
        font-weight: 600;
        letter-spacing: 0.02em;
        text-transform: uppercase;
        color: var(--sr-faint);
        margin: 1.6rem 0 0.7rem;
    }
    .srh-date-group::after { content: ''; flex: 1; height: 1px; background: var(--sr-line); }
    .srh-note { font-size: 0.8125rem; color: var(--sr-muted); }
    .sr-only {
        position: absolute;
        width: 1px;
        height: 1px;
        padding: 0;
        margin: -1px;
        overflow: hidden;
        clip: rect(0 0 0 0);
        white-space: nowrap;
        border: 0;
    }
    .srh-note-title {
        font-size: 0.8125rem;
        font-weight: 600;
        color: var(--sr-muted);
        margin: 1rem 0 0.7rem;
    }
    .srh-brand-title, .hero-fixture-vs, .featured-story-title, .telemetry-card-title,
    .match-versus, .squad-card-name, .pulse-panel-title, .srh-date-group,
    .srh-empty h3, .srh-note-title, .srh-section-title { padding: 0 !important; }
    .srh-result-count {
        font-size: 0.8125rem;
        color: var(--sr-muted);
        margin: 0.3rem 0 0.8rem;
    }
    .srh-result-count strong { color: var(--sr-ink); font-weight: 600; }
    .srh-active-filter {
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
        background: var(--sr-accent-soft);
        color: var(--sr-accent-ink);
        border-radius: var(--pill);
        padding: 0.28rem 0.7rem;
        font-size: 0.75rem;
        font-weight: 500;
        margin: 0 0 0.85rem;
    }
    .srh-active-filter span { color: var(--sr-muted); font-weight: 500; }
    .srh-empty {
        background: var(--glass);
        -webkit-backdrop-filter: var(--glass-blur);
        backdrop-filter: var(--glass-blur);
        border-radius: var(--r-lg);
        box-shadow: inset 0 1px 0 var(--rim-top), 0 0 0 1px var(--glass-line), var(--shadow-card);
        padding: 3rem 1.5rem;
        text-align: center;
        margin: 1rem 0;
    }
    .srh-empty h3 { font-size: 1.05rem; font-weight: 600; color: var(--sr-ink); margin: 0 0 0.35rem; }
    .srh-empty p { font-size: 0.9375rem; color: var(--sr-muted); line-height: 1.55; margin: 0 auto; max-width: 48ch; }

    /* ── Tabs: glass segmented control ──────────────────────────────────── */
    .stTabs [role="tablist"],
    .stTabs [data-baseweb="tab-list"] {
        display: inline-flex !important;
        gap: 2px;
        width: fit-content !important;
        max-width: 100%;
        align-self: flex-start;
        padding: 3px;
        background: var(--track) !important;
        border: 0 !important;
        border-radius: var(--pill) !important;
        -webkit-backdrop-filter: blur(12px) saturate(1.8);
        backdrop-filter: blur(12px) saturate(1.8);
        box-shadow:
            inset 0 1px 2px rgba(10, 10, 10, 0.06),
            inset 0 0 0 1px rgba(255, 255, 255, 0.30),
            0 1px 2px rgba(10, 10, 10, 0.05);
        margin-bottom: 1.4rem;
    }
    .stTabs [data-baseweb="tab"],
    .stTabs [data-testid="stTab"] {
        min-height: 34px;
        padding: 0 0.9rem;
        border: 0 !important;
        border-radius: var(--pill) !important;
        background: transparent !important;
        color: var(--sr-muted);
        font-family: var(--sans) !important;
        font-size: 0.8125rem !important;
        font-weight: 500 !important;
        cursor: pointer;
        transition: background 0.18s var(--ease), color 0.18s var(--ease), box-shadow 0.18s var(--ease);
    }
    .stTabs [data-baseweb="tab"] p,
    .stTabs [data-testid="stTab"] p,
    .stTabs [data-testid="stTab"] div[data-testid="stMarkdownContainer"] {
        font-family: var(--sans) !important;
        font-size: 0.8125rem !important;
        font-weight: 500 !important;
        color: inherit !important;
    }
    .stTabs [data-baseweb="tab"]:hover,
    .stTabs [data-testid="stTab"]:hover { color: var(--sr-ink); }
    .stTabs [aria-selected="true"],
    .stTabs [data-testid="stTab"][data-selected="true"] {
        background: var(--thumb) !important;
        color: var(--sr-ink) !important;
        box-shadow:
            0 1px 2px rgba(10, 10, 10, 0.10),
            0 4px 12px -6px rgba(10, 10, 10, 0.24),
            inset 0 1px 0 rgba(255, 255, 255, 1);
    }
    .stTabs [data-baseweb="tab-border"],
    .stTabs [data-baseweb="tab-highlight"],
    .stTabs [class*="SelectionIndicator"] { display: none !important; }

    /* ── Controls: glass fields and capsules ────────────────────────────── */
    .stTextInput label, .stSelectbox label, .stMultiSelect label, .stCheckbox label {
        font-size: 0.8125rem !important;
        font-weight: 500 !important;
        color: var(--sr-muted) !important;
        letter-spacing: 0;
        margin-bottom: 0.35rem !important;
    }
    .stTextInput div[data-baseweb="input"],
    .stTextInput div[data-baseweb="base-input"] {
        background: var(--field) !important;
        border: 0 !important;
        border-radius: var(--r-sm) !important;
        -webkit-backdrop-filter: blur(14px) saturate(1.9);
        backdrop-filter: blur(14px) saturate(1.9);
        box-shadow:
            inset 0 1px 2px rgba(10, 10, 10, 0.05),
            inset 0 0 0 1px rgba(255, 255, 255, 0.4),
            0 0 0 1px var(--glass-line),
            0 1px 2px rgba(10, 10, 10, 0.04) !important;
        transition: box-shadow 0.18s var(--ease), background 0.18s var(--ease);
    }
    .stTextInput div[data-baseweb="input"]:focus-within,
    .stTextInput div[data-baseweb="base-input"]:focus-within {
        background: var(--field-active) !important;
        box-shadow:
            0 0 0 1px var(--sr-accent),
            0 0 0 4px rgba(242, 101, 34, 0.16),
            0 1px 2px rgba(10, 10, 10, 0.04) !important;
    }
    .stTextInput input {
        background: transparent !important;
        border: 0 !important;
        box-shadow: none !important;
        color: var(--sr-ink) !important;
        font-family: var(--sans) !important;
        font-size: 0.9375rem !important;
        min-height: 42px !important;
        padding: 0.55rem 0.8rem !important;
    }
    .stTextInput input::placeholder { color: var(--sr-faint) !important; opacity: 1; }
    .st-key-story_search,
    [data-testid="stTextInput"]:has(input[aria-label="Search stories"]) { max-width: 30rem; }
    .stSelectbox div[data-baseweb="select"] > div {
        min-height: 42px;
        background: var(--field) !important;
        border: 0 !important;
        border-radius: var(--r-sm) !important;
        color: var(--sr-ink) !important;
        font-size: 0.9rem !important;
        box-shadow:
            inset 0 0 0 1px rgba(255, 255, 255, 0.4),
            0 0 0 1px var(--glass-line),
            0 1px 2px rgba(10, 10, 10, 0.04) !important;
        transition: box-shadow 0.18s var(--ease), background 0.18s var(--ease);
    }
    .stSelectbox div[data-baseweb="select"] > div:hover { background: rgba(255, 255, 255, 0.66) !important; }
    .stSelectbox div[data-baseweb="select"] > div:focus-within {
        box-shadow: 0 0 0 1px var(--sr-accent), 0 0 0 4px rgba(242, 101, 34, 0.16) !important;
    }
    .stSelectbox svg { fill: var(--sr-muted) !important; }
    [data-baseweb="popover"] [role="listbox"] {
        border-radius: var(--r) !important;
        border: 0 !important;
        background: rgba(250, 250, 252, 0.92) !important;
        -webkit-backdrop-filter: blur(28px) saturate(1.8);
        backdrop-filter: blur(28px) saturate(1.8);
        box-shadow: inset 0 1px 0 #FFFFFF, 0 0 0 1px rgba(10, 10, 10, 0.08), 0 24px 60px -24px rgba(10, 10, 10, 0.40) !important;
    }
    [data-baseweb="popover"] [role="option"] { min-height: 38px; font-size: 0.875rem; }
    .stCheckbox input { accent-color: var(--sr-accent); }

    .stButton button, .stDownloadButton button, .stFormSubmitButton button {
        min-height: 38px;
        padding: 0 1rem;
        border: 0 !important;
        border-radius: var(--pill) !important;
        background: var(--field) !important;
        color: var(--sr-ink) !important;
        font-family: var(--sans) !important;
        font-size: 0.8125rem !important;
        font-weight: 500 !important;
        box-shadow:
            inset 0 1px 0 rgba(255, 255, 255, 0.9),
            0 0 0 1px var(--glass-line),
            0 1px 3px rgba(10, 10, 10, 0.07) !important;
        transition: background 0.18s var(--ease), box-shadow 0.18s var(--ease), transform 0.14s var(--ease-spring);
    }
    .stButton button:hover, .stDownloadButton button:hover, .stFormSubmitButton button:hover {
        background: var(--field-active) !important;
        color: var(--sr-ink) !important;
        transform: translateY(-1px);
        box-shadow:
            inset 0 1px 0 rgba(255, 255, 255, 0.9),
            0 0 0 1px rgba(10, 10, 10, 0.10),
            0 6px 16px -10px rgba(10, 10, 10, 0.40) !important;
    }
    .stButton button:active, .stDownloadButton button:active { transform: scale(0.985); }
    .stButton button[kind="primary"], .stButton button[data-testid="stBaseButton-primary"] {
        background: rgba(12, 12, 14, 0.88) !important;
        color: #FFFFFF !important;
        box-shadow:
            inset 0 1px 0 rgba(255, 255, 255, 0.16),
            inset 0 -1px 0 rgba(0, 0, 0, 0.30),
            0 1px 2px rgba(10, 10, 10, 0.30),
            0 10px 24px -12px rgba(10, 10, 10, 0.60) !important;
    }
    .stButton button[kind="primary"]:hover, .stButton button[data-testid="stBaseButton-primary"]:hover {
        background: rgba(20, 20, 24, 0.94) !important;
        color: #FFFFFF !important;
    }
    .stButton button:disabled { opacity: 0.45; box-shadow: none !important; transform: none !important; }
    .stButton button p { font-weight: 500 !important; white-space: nowrap; }

    /* ── Coverage strip ─────────────────────────────────────────────────── */
    .telemetry-strip {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        background: rgba(255, 255, 255, 0.52);
        -webkit-backdrop-filter: var(--glass-blur);
        backdrop-filter: var(--glass-blur);
        border-radius: var(--r-lg);
        box-shadow:
            inset 0 1px 0 var(--rim-top),
            0 0 0 1px var(--glass-line),
            var(--shadow-card);
        margin: 1.4rem 0 1.6rem;
        overflow: hidden;
    }
    .telemetry-metric-pill {
        display: flex;
        flex-direction: column;
        gap: 0.1rem;
        padding: 0.95rem 1.2rem;
        border-left: 1px solid var(--sr-line);
        min-width: 0;
    }
    .telemetry-metric-pill:first-child { border-left: 0; }
    .telemetry-metric-num {
        font-family: var(--mono) !important;
        font-size: 1.5rem;
        font-weight: 500;
        line-height: 1.1;
        letter-spacing: -0.04em;
        color: var(--sr-ink);
        font-variant-numeric: tabular-nums;
    }
    .telemetry-metric-lbl {
        font-size: 0.75rem;
        font-weight: 500;
        color: var(--sr-muted);
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }

    /* ── Matchday hero: liquid gradient under glass ─────────────────────── */
    .hero-fixture-card {
        position: relative;
        overflow: hidden;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 1.5rem;
        background:
            radial-gradient(90% 130% at 96% -10%, rgba(255, 138, 61, 0.72), rgba(255, 138, 61, 0) 56%),
            radial-gradient(80% 120% at -10% 110%, rgba(109, 74, 255, 0.42), rgba(109, 74, 255, 0) 58%),
            linear-gradient(135deg, #150A14 0%, #2A0C18 52%, #4E1024 100%);
        border-radius: var(--r-xl);
        padding: 1.75rem;
        margin: 1.2rem 0 1rem;
        box-shadow:
            inset 0 1px 0 rgba(255, 255, 255, 0.30),
            inset 0 -1px 0 rgba(0, 0, 0, 0.40),
            0 0 0 1px rgba(255, 255, 255, 0.10),
            0 30px 70px -36px rgba(40, 10, 30, 0.85);
    }
    .hero-fixture-card::after {
        content: '';
        position: absolute;
        inset: 0;
        background: linear-gradient(180deg, rgba(255, 255, 255, 0.16), transparent 45%);
        pointer-events: none;
    }
    .hero-fixture-left { flex: 1; min-width: 260px; position: relative; z-index: 1; }
    .hero-fixture-tag {
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
        padding: 0.28rem 0.65rem;
        margin-bottom: 0.8rem;
        border-radius: var(--pill);
        background: rgba(255, 255, 255, 0.12);
        -webkit-backdrop-filter: blur(12px) saturate(1.6);
        backdrop-filter: blur(12px) saturate(1.6);
        box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.28), 0 0 0 1px rgba(255, 255, 255, 0.14);
        font-size: 0.75rem;
        font-weight: 500;
        color: #FFFFFF;
    }
    .hero-fixture-tag::before {
        content: '';
        width: 6px;
        height: 6px;
        border-radius: 50%;
        background: #FFFFFF;
        flex-shrink: 0;
    }
    .hero-fixture-tag-live::before { background: #FFD6D2; animation: live-pulse 2.4s ease-in-out infinite; }
    h2.hero-fixture-vs {
        font-size: clamp(1.9rem, 1.4rem + 1.5vw, 2.7rem);
        font-weight: 600;
        letter-spacing: -0.04em;
        color: #FFFFFF;
        margin: 0 0 0.65rem;
        line-height: 1.08;
    }
    .hero-fixture-details {
        display: flex;
        gap: 0.3rem 1.1rem;
        font-size: 0.875rem;
        color: rgba(255, 255, 255, 0.82);
        font-weight: 400;
        flex-wrap: wrap;
    }
    .hero-fixture-details strong { color: #FFFFFF; font-weight: 600; }
    .hero-fixture-card .srh-crex-link {
        display: inline-flex;
        margin-top: 0.9rem;
        padding: 0.36rem 0.75rem;
        border-radius: var(--pill);
        background: rgba(255, 255, 255, 0.10);
        -webkit-backdrop-filter: blur(12px) saturate(1.6);
        backdrop-filter: blur(12px) saturate(1.6);
        box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.26), 0 0 0 1px rgba(255, 255, 255, 0.12);
        color: #FFFFFF !important;
        font-size: 0.8125rem;
        font-weight: 500;
    }
    .hero-fixture-card .srh-crex-link:hover { background: rgba(255, 255, 255, 0.20); text-decoration: none !important; }
    .hero-fixture-right {
        text-align: left;
        padding: 0.95rem 1.2rem;
        border-radius: var(--r-lg);
        background: rgba(255, 255, 255, 0.15);
        -webkit-backdrop-filter: blur(22px) saturate(1.7);
        backdrop-filter: blur(22px) saturate(1.7);
        box-shadow:
            inset 0 1px 0 rgba(255, 255, 255, 0.40),
            inset 0 0 0 1px rgba(255, 255, 255, 0.18),
            0 8px 24px -16px rgba(20, 4, 12, 0.7);
        position: relative;
        z-index: 1;
    }
    .hero-countdown-val {
        display: flex;
        align-items: center;
        justify-content: flex-start;
        gap: 0.55rem;
        font-family: var(--mono) !important;
        font-size: 1.625rem;
        font-weight: 500;
        letter-spacing: -0.04em;
        color: #FFFFFF;
        line-height: 1.1;
        font-variant-numeric: tabular-nums;
    }
    .hero-countdown-val::before {
        content: '';
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background: #FFFFFF;
        flex-shrink: 0;
    }
    .hero-countdown-val-live::before { background: #FF6B61; animation: live-pulse 2.4s ease-in-out infinite; }
    .hero-countdown-lbl {
        font-size: 0.75rem;
        color: rgba(255, 255, 255, 0.78);
        font-weight: 500;
        margin-top: 0.3rem;
    }
    .srh-live-pulse-dot {
        width: 7px;
        height: 7px;
        background: var(--sr-accent);
        border-radius: 50%;
        animation: live-pulse 2.4s ease-in-out infinite;
        flex-shrink: 0;
    }
    @keyframes live-pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.3; }
    }

    /* ── Stats ──────────────────────────────────────────────────────────── */
    .srh-stat-grid {
        display: flex;
        flex-wrap: wrap;
        gap: 0.7rem;
        margin: 1rem 0 1.4rem;
    }
    .srh-stat { flex: 1 1 110px; }
    .srh-stat {
        background: var(--glass);
        -webkit-backdrop-filter: var(--glass-blur);
        backdrop-filter: var(--glass-blur);
        border-radius: var(--r);
        padding: 1rem 1.1rem;
        box-shadow: inset 0 1px 0 var(--rim-top), 0 0 0 1px var(--glass-line), var(--shadow-card);
    }
    .srh-stat-num {
        font-family: var(--mono) !important;
        font-size: 1.5rem;
        font-weight: 500;
        line-height: 1.1;
        letter-spacing: -0.04em;
        color: var(--sr-ink);
        font-variant-numeric: tabular-nums;
    }
    .srh-stat.is-info .srh-stat-num { font-family: var(--sans) !important; font-size: 1rem; letter-spacing: -0.02em; line-height: 1.35; }
    .srh-stat-lbl {
        margin-top: 0.2rem;
        font-size: 0.75rem;
        font-weight: 500;
        color: var(--sr-muted);
        line-height: 1.4;
    }

    /* ── Featured story ─────────────────────────────────────────────────── */
    a.featured-story-link {
        display: block;
        color: inherit !important;
        text-decoration: none !important;
        margin-bottom: 0.8rem;
        border-radius: var(--r-lg);
    }
    a.featured-story-link:focus-visible { outline: 2px solid var(--sr-accent); outline-offset: 3px; }
    .featured-story-card {
        position: relative;
        background: var(--glass-strong);
        -webkit-backdrop-filter: var(--glass-blur);
        backdrop-filter: var(--glass-blur);
        border-radius: var(--r-lg);
        padding: 1.6rem;
        box-shadow:
            inset 0 1px 0 var(--rim-top),
            0 0 0 1px var(--glass-line),
            var(--shadow-card);
        transition: box-shadow 0.22s var(--ease), transform 0.22s var(--ease-spring), background 0.22s var(--ease);
    }
    a.featured-story-link:hover .featured-story-card {
        background: rgba(255, 255, 255, 0.88);
        box-shadow: inset 0 1px 0 #FFFFFF, 0 0 0 1px rgba(10, 10, 10, 0.10), var(--shadow-lift);
        transform: translateY(-2px);
    }
    .featured-badge-bar {
        display: flex;
        gap: 0.4rem;
        align-items: center;
        flex-wrap: wrap;
        margin-bottom: 0.8rem;
    }
    .badge-hero-top {
        display: inline-flex;
        align-items: center;
        gap: 0.35rem;
        background: var(--sr-accent-soft);
        color: var(--sr-accent-ink);
        border-radius: var(--pill);
        padding: 0.2rem 0.6rem;
        font-size: 0.6875rem;
        font-weight: 600;
    }
    .badge-hero-top::before {
        content: '';
        width: 5px;
        height: 5px;
        border-radius: 50%;
        background: currentColor;
    }
    h2.featured-story-title {
        font-size: clamp(1.45rem, 1.2rem + 0.8vw, 1.9rem);
        font-weight: 600;
        letter-spacing: -0.035em;
        color: var(--sr-ink);
        line-height: 1.24;
        margin: 0 0 0.55rem;
        display: -webkit-box;
        -webkit-line-clamp: 4;
        -webkit-box-orient: vertical;
        overflow: hidden;
    }
    a.featured-story-link:hover h2.featured-story-title { color: var(--sr-accent-ink); }
    .featured-story-desc {
        color: var(--sr-muted);
        font-size: 0.9375rem;
        line-height: 1.6;
        margin: 0 0 1rem;
        font-weight: 400;
        display: -webkit-box !important;
        -webkit-line-clamp: 3;
        -webkit-box-orient: vertical;
        overflow: hidden !important;
    }
    .featured-story-footer {
        display: flex;
        align-items: center;
        gap: 0.4rem 0.75rem;
        flex-wrap: wrap;
        border-top: 1px solid var(--sr-line);
        padding-top: 0.75rem;
        font-size: 0.75rem;
        color: var(--sr-muted);
        font-weight: 500;
    }

    /* ── Story rows ─────────────────────────────────────────────────────── */
    a.telemetry-card-link {
        display: block;
        color: inherit !important;
        text-decoration: none !important;
        margin-bottom: 0.65rem;
        border-radius: var(--r);
    }
    a.telemetry-card-link:focus-visible { outline: 2px solid var(--sr-accent); outline-offset: 3px; }
    .telemetry-news-card {
        background: var(--glass);
        -webkit-backdrop-filter: var(--glass-blur);
        backdrop-filter: var(--glass-blur);
        border-radius: var(--r);
        padding: 1.05rem 1.2rem;
        box-shadow: inset 0 1px 0 var(--rim-top), 0 0 0 1px var(--glass-line), 0 1px 2px rgba(10, 10, 10, 0.03);
        transition: box-shadow 0.2s var(--ease), transform 0.2s var(--ease-spring), background 0.2s var(--ease);
    }
    a.telemetry-card-link:hover .telemetry-news-card {
        background: rgba(255, 255, 255, 0.82);
        box-shadow: inset 0 1px 0 #FFFFFF, 0 0 0 1px rgba(10, 10, 10, 0.09), var(--shadow-card);
        transform: translateY(-1px);
    }
    .telemetry-card-tags {
        display: flex;
        gap: 0.35rem;
        align-items: center;
        flex-wrap: wrap;
        margin-bottom: 0.5rem;
    }
    .chip-player, .chip-squad, .chip-league, .chip-new {
        box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.55);
        display: inline-flex;
        align-items: center;
        gap: 0.3rem;
        padding: 0.16rem 0.5rem;
        border-radius: var(--pill);
        font-size: 0.6875rem;
        font-weight: 500;
        line-height: 1.4;
        white-space: nowrap;
    }
    .chip-player { background: rgba(242, 101, 34, 0.12); color: var(--sr-accent-ink); }
    .chip-squad, .chip-league { background: rgba(10, 10, 10, 0.05); color: var(--sr-muted); }
    .chip-new { background: var(--sr-red-soft); color: var(--sr-red); font-weight: 600; }
    .chip-new::before { content: ''; width: 5px; height: 5px; border-radius: 50%; background: currentColor; }
    h3.telemetry-card-title {
        font-size: 1.0625rem;
        font-weight: 600;
        letter-spacing: -0.025em;
        color: var(--sr-ink);
        margin: 0 0 0.3rem;
        line-height: 1.4;
    }
    a.telemetry-card-link:hover h3.telemetry-card-title { color: var(--sr-accent-ink); }
    .telemetry-card-desc {
        color: var(--sr-muted);
        font-size: 0.875rem;
        line-height: 1.55;
        margin: 0 0 0.7rem;
        font-weight: 400;
        display: -webkit-box !important;
        -webkit-line-clamp: 2;
        -webkit-box-orient: vertical;
        overflow: hidden !important;
    }
    .telemetry-card-footer {
        display: flex;
        align-items: center;
        gap: 0.4rem 0.75rem;
        flex-wrap: wrap;
        font-size: 0.75rem;
        color: var(--sr-muted);
        border-top: 1px solid var(--sr-line-soft);
        padding-top: 0.6rem;
        font-weight: 500;
    }
    .source-tag { color: var(--sr-muted); font-weight: 500; display: inline-flex; align-items: center; }
    .time-tag { color: var(--sr-faint); font-weight: 500; font-variant-numeric: tabular-nums; }
    .link-action {
        margin-left: auto;
        padding-left: 0.75rem;
        border-left: 1px solid var(--sr-line);
        color: var(--sr-muted);
        font-weight: 500;
        font-size: 0.75rem;
        white-space: nowrap;
    }
    .featured-story-footer .link-action { color: var(--sr-accent-ink); }
    a.telemetry-card-link:hover .link-action { color: var(--sr-accent-ink); }
    .source-fav-icon {
        width: 16px;
        height: 16px;
        vertical-align: -3px;
        border-radius: 4px;
        margin-right: 5px;
        display: inline-block;
    }

    /* ── Latest headlines rail ──────────────────────────────────────────── */
    .pulse-panel {
        position: sticky;
        top: 1rem;
        background: var(--glass);
        -webkit-backdrop-filter: blur(24px) saturate(1.9);
        backdrop-filter: blur(24px) saturate(1.9);
        border-radius: var(--r-lg);
        padding: 1.1rem 1.15rem;
        box-shadow:
            inset 0 1px 0 var(--rim-top),
            0 0 0 1px var(--glass-line),
            var(--shadow-card);
    }
    h2.pulse-panel-title {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 0.5rem;
        margin: 0 0 0.9rem;
        font-size: 0.8125rem;
        font-weight: 600;
        color: var(--sr-ink);
    }
    ol.pulse-list { list-style: none; margin: 0; padding: 0; }
    .pulse-item-dark {
        position: relative;
        padding: 0 0 0.8rem 0;
        margin: 0 0 0.8rem;
        border-bottom: 1px solid var(--sr-line-soft);
    }
    .pulse-item-dark:last-child { margin-bottom: 0; padding-bottom: 0; border-bottom: 0; }
    .pulse-time-dark {
        font-family: var(--mono) !important;
        font-size: 0.6875rem;
        color: var(--sr-faint);
        font-weight: 400;
        margin-bottom: 0.2rem;
        font-variant-numeric: tabular-nums;
    }
    .pulse-panel a.pulse-headline-dark {
        display: -webkit-box;
        -webkit-line-clamp: 3;
        -webkit-box-orient: vertical;
        overflow: hidden;
        font-size: 0.875rem;
        color: var(--sr-body) !important;
        font-weight: 500;
        line-height: 1.45;
        text-decoration: none !important;
    }
    .pulse-panel a.pulse-headline-dark:hover { color: var(--sr-accent-ink) !important; }

    /* ── Matchday cards ─────────────────────────────────────────────────── */
    .broadcast-match-card {
        background: var(--glass);
        -webkit-backdrop-filter: var(--glass-blur);
        backdrop-filter: var(--glass-blur);
        border-radius: var(--r);
        padding: 1.15rem 1.25rem;
        margin-bottom: 0.7rem;
        box-shadow: inset 0 1px 0 var(--rim-top), 0 0 0 1px var(--glass-line), var(--shadow-card);
        transition: box-shadow 0.2s var(--ease), transform 0.2s var(--ease-spring), background 0.2s var(--ease);
    }
    .match-card-grid {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 0.7rem;
        margin-bottom: 0.45rem;
    }
    .match-card-grid .broadcast-match-card { height: 100%; margin-bottom: 0; }
    .broadcast-match-card:hover {
        background: rgba(255, 255, 255, 0.82);
        box-shadow: inset 0 1px 0 #FFFFFF, 0 0 0 1px rgba(10, 10, 10, 0.09), var(--shadow-lift);
        transform: translateY(-1px);
    }
    .broadcast-match-card-live {
        background: rgba(255, 255, 255, 0.68);
        box-shadow:
            inset 3px 0 0 var(--sr-red),
            inset 0 1px 0 var(--rim-top),
            0 0 0 1px rgba(224, 45, 36, 0.18),
            var(--shadow-card);
    }
    .broadcast-match-header {
        display: flex;
        align-items: center;
        gap: 0.5rem;
        margin-bottom: 0.55rem;
        flex-wrap: wrap;
    }
    h3.match-versus {
        font-size: 1.125rem;
        font-weight: 600;
        letter-spacing: -0.03em;
        color: var(--sr-ink);
        margin: 0 0 0.4rem;
        line-height: 1.35;
    }
    .match-meta { color: var(--sr-muted); font-size: 0.8125rem; font-weight: 400; line-height: 1.6; }
    .match-meta strong { color: var(--sr-body); font-weight: 600; }
    .match-players { color: var(--sr-body); font-size: 0.8125rem; margin-top: 0.4rem; line-height: 1.6; }
    .match-players strong { font-weight: 600; color: var(--sr-ink); }
    .match-franchises { display: flex; gap: 0.35rem; flex-wrap: wrap; margin-top: 0.5rem; }
    .status-pill {
        box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.55);
        font-size: 0.6875rem;
        font-weight: 600;
        padding: 3px 9px;
        border-radius: var(--pill);
        display: inline-flex;
        align-items: center;
        gap: 6px;
    }
    .status-pill::before { content: ''; width: 6px; height: 6px; border-radius: 50%; background: currentColor; }
    .status-pill-live { background: var(--sr-red-soft); color: var(--sr-red); }
    .status-pill-live::before { animation: live-pulse 2.4s ease-in-out infinite; }
    .status-pill-upcoming { background: rgba(10, 10, 10, 0.05); color: var(--sr-muted); }
    .status-pill-completed { background: rgba(10, 10, 10, 0.04); color: var(--sr-faint); }
    .match-league { font-size: 0.75rem; font-weight: 500; color: var(--sr-muted); }
    .match-venue { font-size: 0.75rem; color: var(--sr-faint); }
    .srh-crex-link {
        display: inline-block;
        margin-top: 0.6rem;
        color: var(--sr-accent-ink) !important;
        font-weight: 500;
        font-size: 0.8125rem;
        text-decoration: none !important;
    }
    .srh-crex-link:hover { color: var(--sr-accent) !important; text-decoration: underline !important; }

    /* ── Squad directory ────────────────────────────────────────────────── */
    .srh-card-grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(230px, 1fr));
        gap: 0.7rem;
        margin-bottom: 0.5rem;
    }
    .squad-player-card {
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        min-height: 122px;
        background: var(--glass);
        -webkit-backdrop-filter: var(--glass-blur);
        backdrop-filter: var(--glass-blur);
        border-radius: var(--r);
        padding: 1rem 1.05rem;
        box-shadow: inset 0 1px 0 var(--rim-top), 0 0 0 1px var(--glass-line), var(--shadow-card);
        transition: box-shadow 0.2s var(--ease), transform 0.2s var(--ease-spring), background 0.2s var(--ease);
    }
    .squad-player-card:hover {
        background: rgba(255, 255, 255, 0.82);
        box-shadow: inset 0 1px 0 #FFFFFF, 0 0 0 1px rgba(10, 10, 10, 0.09), var(--shadow-lift);
        transform: translateY(-1px);
    }
    .srh-card-top {
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        gap: 0.4rem;
        margin-bottom: 0.5rem;
    }
    .srh-badge-row { display: flex; gap: 0.3rem; flex-wrap: wrap; }
    .squad-flag { font-size: 1.05rem; line-height: 1; flex-shrink: 0; }
    .squad-coach-badge {
        color: var(--sr-accent-ink);
        background: var(--sr-accent-soft);
        padding: 2px 7px;
        border-radius: var(--pill);
        font-size: 0.625rem;
        font-weight: 600;
    }
    .squad-captain-badge {
        color: var(--sr-amber);
        background: var(--sr-amber-soft);
        padding: 2px 7px;
        border-radius: var(--pill);
        font-size: 0.625rem;
        font-weight: 600;
    }
    .squad-tag {
        color: var(--sr-muted);
        background: rgba(10, 10, 10, 0.05);
        padding: 2px 7px;
        border-radius: var(--pill);
        font-size: 0.625rem;
        font-weight: 500;
    }
    h3.squad-card-name {
        font-size: 1rem;
        font-weight: 600;
        letter-spacing: -0.025em;
        color: var(--sr-ink);
        margin: 0 0 0.15rem;
    }
    .squad-card-role { font-size: 0.8125rem; color: var(--sr-muted); font-weight: 400; line-height: 1.45; }
    .squad-card-footer {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 0.5rem;
        border-top: 1px solid var(--sr-line-soft);
        padding-top: 0.5rem;
        margin-top: 0.8rem;
        font-size: 0.75rem;
        color: var(--sr-faint);
    }
    .squad-card-note { color: var(--sr-accent-ink); font-size: 0.75rem; font-weight: 500; }

    /* ── Alerts & loading ───────────────────────────────────────────────── */
    [data-testid="stAlert"] {
        border-radius: var(--r-sm) !important;
        border: 0 !important;
        background: rgba(255, 255, 255, 0.6) !important;
        box-shadow: inset 0 1px 0 var(--rim-top), 0 0 0 1px var(--glass-line) !important;
        color: var(--sr-body) !important;
    }
    [data-testid="stSkeleton"], [data-testid="stSkeletonElement"] {
        border-radius: var(--r) !important;
        background: linear-gradient(90deg, rgba(10, 10, 10, 0.05) 25%, rgba(255, 255, 255, 0.5) 37%, rgba(10, 10, 10, 0.05) 63%) !important;
        background-size: 400% 100% !important;
        animation: sr-shimmer 1.4s ease infinite !important;
    }
    @keyframes sr-shimmer {
        0% { background-position: 100% 0; }
        100% { background-position: 0 0; }
    }

    /* Squircle corners where the browser can: the Tahoe tell. */
    .block-container, [data-testid="stSidebarContent"], .telemetry-strip,
    .hero-fixture-card, .featured-story-card, .telemetry-news-card,
    .broadcast-match-card, .squad-player-card, .pulse-panel, .srh-stat,
    .srh-empty, .stTabs [role="tablist"], .hero-fixture-right,
    .stTextInput div[data-baseweb="input"], .stSelectbox div[data-baseweb="select"] > div {
        corner-shape: squircle;
    }

    /* ── Responsive ─────────────────────────────────────────────────────── */
    @media (max-width: 1024px) {
        .block-container { margin: 0.75rem 0.75rem 2rem; padding: 1.5rem 1.5rem 2.5rem; }
    }
    @media (max-width: 900px) {
        .block-container { margin: 0.5rem; padding: 1.25rem 1rem 2.5rem; border-radius: var(--r-lg); }
        section[data-testid="stSidebar"] { padding: 8px !important; }
        h1.srh-brand-title { max-width: 100%; }
        .srh-brand-header { gap: 1rem; }
        .srh-live-badge { order: 3; }
        .hero-fixture-card { padding: 1.35rem; align-items: flex-start; }
        .hero-fixture-right { width: 100%; }
        .pulse-panel { position: static; }
        [data-testid="stHorizontalBlock"] { flex-wrap: wrap !important; gap: 0.75rem !important; }
        [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
            flex: 1 1 100% !important;
            width: 100% !important;
            min-width: 100% !important;
        }
        [data-testid="stColumn"]:has(.pulse-panel) { display: none !important; }
        /* Filter rows keep their columns side by side; only the feed stacks. */
        [data-testid="stHorizontalBlock"]:has(.stSelectbox):not(:has(.pulse-panel, .srh-card-grid)) > [data-testid="stColumn"] {
            flex: 1 1 0 !important;
            width: auto !important;
            min-width: 0 !important;
        }
        .srh-card-grid { grid-template-columns: repeat(auto-fill, minmax(210px, 1fr)); }
        .match-card-grid { grid-template-columns: 1fr; }
        .featured-story-card { padding: 1.3rem; }
        .link-action { margin-left: 0; padding-left: 0; border-left: 0; }
    }
    @media (max-width: 560px) {
        .block-container { margin: 0.35rem; padding: 1rem 0.9rem 2rem; }
        h1.srh-brand-title { font-size: 2.35rem; }
        .srh-brand-subtitle { font-size: 0.95rem; }
        .telemetry-strip { grid-template-columns: repeat(2, minmax(0, 1fr)); }
        .telemetry-metric-pill { padding: 0.8rem 1rem; }
        .telemetry-metric-pill:nth-child(3) { border-left: 0; }
        .telemetry-metric-pill:nth-child(n+3) { border-top: 1px solid var(--sr-line); }
        .telemetry-metric-num { font-size: 1.35rem; }
        .srh-card-grid { grid-template-columns: 1fr; }
        .stTabs [role="tablist"] { width: 100% !important; }
        .stTabs [data-testid="stTab"] { flex: 1; justify-content: center; }
        .st-key-story_search,
        [data-testid="stTextInput"]:has(input[aria-label="Search stories"]) { max-width: 100%; }
        h2.featured-story-title { font-size: 1.35rem; }
        .featured-story-desc { -webkit-line-clamp: 4; }
        .featured-story-footer .meta-dot,
        .telemetry-card-footer .meta-dot { display: none; }
        .hero-fixture-card { margin-top: 1rem; }
        .broadcast-match-card { padding: 1rem; }
        .match-meta, .match-players { font-size: 0.78rem; }
    }
    @media (prefers-reduced-motion: reduce) {
        *, *::before, *::after {
            animation-duration: 0.01ms !important;
            animation-iteration-count: 1 !important;
            transition-duration: 0.01ms !important;
            scroll-behavior: auto !important;
        }
        .srh-live-pulse-dot,
        .hero-countdown-val-live::before,
        .status-pill-live::before { animation: none; }
    }
</style>
"""

def find_good_link_for_story(n):
    """Returns a valid article link, falling back to Google News search."""
    if n.get("link") and n["link"] != "#":
        return n["link"]
    return f"https://news.google.com/search?q={urllib.parse.quote(str(n.get('player_name', '')) + ' cricket')}"
def guess_which_league(title, summary):
    """Detects competition for badge display."""
    text = (str(title) + " " + str(summary)).lower()
    if any(k in text for k in ["the hundred", "hundred", "london spirit", "super giants", "welsh fire", "trent rockets", "southern brave"]):
        return "The Hundred"
    elif any(k in text for k in ["sa20", "sunrisers eastern cape", "pretoria capitals", "paarl royals"]):
        return "SA20"
    elif any(k in text for k in ["ipl", "indian premier league", "sunrisers hyderabad"]):
        return "IPL"
    elif any(k in text for k in ["t20i", "odi", "test", "india tour", "world cup", "wtc"]):
        return "International cricket"
    return "World cricket"
def how_long_ago(pub_ts):
    """Formats timestamp into relative human readable time string."""
    if not pub_ts or pub_ts <= 0:
        return "Recently"
    diff = time.time() - float(pub_ts)
    if diff < 60:
        return "Just now"
    if diff < 3600:
        return f"{int(diff / 60)} min ago"
    if diff < 86400:
        return f"{int(diff / 3600)} hr ago"
    return "Over a day ago"
def is_this_story_fresh(pub_ts, hours=2):
    """Returns True if article published within last N hours."""
    if not pub_ts or pub_ts <= 0:
        return False
    return (time.time() - float(pub_ts)) < (hours * 3600)
def find_tiny_website_icon(link):
    """Generates Google favicon URL for source domain."""
    try:
        domain = urllib.parse.urlparse(link).netloc
        if domain:
            return f"https://www.google.com/s2/favicons?domain={domain}&sz=16"
    except Exception:
        pass
    return ""
def show_top_part(player_count, franchise_count=4):
    """Renders the page masthead: kicker, display headline and live status."""
    return f"""
    <div class='srh-masthead-kicker'>Hyderabad · Eastern Cape · Leeds</div>
    <div class='srh-brand-header'>
        <div>
            <h1 class='srh-brand-title'>All Sunrisers. <span class='highlight'>One feed.</span></h1>
            <p class='srh-brand-subtitle'>News, fixtures and squads for all {franchise_count} Sunrisers teams — {player_count} players, checked every 15 minutes.</p>
        </div>
        <div class='srh-live-badge'>
            <span class='srh-live-pulse-dot' aria-hidden='true'></span>
            <span>Fan-run · not an official SRH site</span>
        </div>
    </div>
    """
def show_next_match_big_box(next_fixture, status="UPCOMING"):
    """Renders next fixture countdown telemetry bar with dynamic LIVE / UPCOMING status."""
    if not next_fixture:
        return ""
    status = next_fixture.get("status", status) or status
    vs = html_lib.escape(next_fixture.get("vs", ""))
    squad = html_lib.escape(next_fixture.get("squad", ""))
    league = html_lib.escape(next_fixture.get("league", ""))
    date_str = html_lib.escape(next_fixture.get("date_str", ""))
    match_time = html_lib.escape(next_fixture.get("time", ""))
    venue = html_lib.escape(next_fixture.get("venue", "Venue to be confirmed"))
    broadcast = html_lib.escape(next_fixture.get("broadcast", "Check your local listings"))
    if status == "LIVE":
        card_class = "hero-fixture-card hero-fixture-card-live"
        tag_html = f"<div class='hero-fixture-tag hero-fixture-tag-live'>Live now · {league}</div>"
        val_html = "<div class='hero-countdown-val hero-countdown-val-live' aria-live='polite'>Live now</div>"
        lbl_html = f"<div class='hero-countdown-lbl'>{date_str}</div>"
    elif status == "COMPLETED":
        card_class = "hero-fixture-card"
        tag_html = f"<div class='hero-fixture-tag'>Result · {league}</div>"
        val_html = "<div class='hero-countdown-val'>Match ended</div>"
        lbl_html = f"<div class='hero-countdown-lbl'>{date_str}</div>"
    else:
        card_class = "hero-fixture-card"
        tag_html = f"<div class='hero-fixture-tag'>Up next · {league}</div>"
        val_html = f"<div class='hero-countdown-val'>{html_lib.escape(match_time)}</div>"
        lbl_html = f"<div class='hero-countdown-lbl'>{html_lib.escape(date_str)}</div>"
    link_html = ""
    _hero_link = str(next_fixture.get("link", ""))
    if _hero_link.startswith("https://crex.com/cricket-live-score/"):
        link_attr = html_lib.escape(_hero_link, quote=True)
        link_html = (
            f"<a href='{link_attr}' target='_blank' rel='noopener noreferrer' "
            f"class='srh-crex-link'>"
            f"Squad and live score on Crex <span aria-hidden='true'>↗</span></a>"
        )
    return f"""
    <div class='{card_class}'>
        <div class='hero-fixture-left'>
            {tag_html}
            <h2 class='hero-fixture-vs'>{squad} vs {vs}</h2>
            <div class='hero-fixture-details'>
                <span>{venue}</span>
                <span>{broadcast}</span>
            </div>
            {link_html}
        </div>
        <div class='hero-fixture-right'>
            {val_html}
            {lbl_html}
        </div>
    </div>
    """
def show_numbers_at_top(source_count, player_count, live_count):
    """Renders the global coverage strip above the tabs."""
    return f"""
    <div class='telemetry-strip' role='list' aria-label='At a glance'>
        <div class='telemetry-metric-pill' role='listitem'>
            <span class='telemetry-metric-num'>{source_count}</span>
            <span class='telemetry-metric-lbl'>News sites</span>
        </div>
        <div class='telemetry-metric-pill' role='listitem'>
            <span class='telemetry-metric-num'>{player_count}</span>
            <span class='telemetry-metric-lbl'>Players</span>
        </div>
        <div class='telemetry-metric-pill' role='listitem'>
            <span class='telemetry-metric-num'>4</span>
            <span class='telemetry-metric-lbl'>Teams</span>
        </div>
        <div class='telemetry-metric-pill' role='listitem'>
            <span class='telemetry-metric-num'>{live_count}</span>
            <span class='telemetry-metric-lbl'>Stories</span>
        </div>
    </div>
    """
def show_big_story(n):
    """Renders the top article as the featured story, with full article metadata."""
    link = find_good_link_for_story(n)
    link_attr = html_lib.escape(link, quote=True)
    league = guess_which_league(n.get("title", ""), n.get("summary", ""))
    pub_ts = n.get("pub_timestamp", 0)
    ago = how_long_ago(pub_ts)
    favicon = find_tiny_website_icon(link)
    fav_html = (
        f"<img src='{favicon}' class='source-fav-icon' alt='' width='16' height='16' "
        f"loading='lazy' referrerpolicy='no-referrer'>"
        if favicon else ""
    )
    clean_title = html_lib.escape(str(n.get("title", "")).replace("\n", " ").strip())
    clean_summary = html_lib.escape(str(n.get("summary", "")).replace("\n", " ").strip())
    player_name = html_lib.escape(str(n.get("player_name", "")).strip())
    franchise = html_lib.escape(str(n.get("franchise", "")).strip())
    source = html_lib.escape(str(n.get("source", "")).strip())
    pub_at = html_lib.escape(str(n.get("published_at", "")).strip())
    return (
        f"<a href='{link_attr}' target='_blank' rel='noopener noreferrer' class='featured-story-link'>"
        f"<div class='featured-story-card'>"
        f"<div class='featured-badge-bar'>"
        f"<span class='badge-hero-top'>Top story</span>"
        f"<span class='chip-player'>{player_name}</span>"
        f"<span class='chip-squad'>{franchise}</span>"
        f"<span class='chip-league'>{league}</span>"
        f"</div>"
        f"<h2 class='featured-story-title'>{clean_title}</h2>"
        f"<div class='featured-story-desc'>{clean_summary}</div>"
        f"<div class='featured-story-footer'>"
        f"<span class='time-tag' title='{pub_at}'>{ago}</span>"
        f"<span class='meta-dot' aria-hidden='true'>·</span>"
        f"<span class='source-tag'>{fav_html}{source}</span>"
        f"<span class='link-action'>Read story <span aria-hidden='true'>↗</span></span>"
        f"</div>"
        f"</div>"
        f"</a>"
    )
def show_story_card(n):
    """Renders a standard news item card."""
    link = find_good_link_for_story(n)
    link_attr = html_lib.escape(link, quote=True)
    league = guess_which_league(n.get("title", ""), n.get("summary", ""))
    pub_ts = n.get("pub_timestamp", 0)
    ago = how_long_ago(pub_ts)
    new_badge = "<span class='chip-new'>New</span>" if is_this_story_fresh(pub_ts) else ""
    favicon = find_tiny_website_icon(link)
    fav_html = (
        f"<img src='{favicon}' class='source-fav-icon' alt='' width='16' height='16' "
        f"loading='lazy' referrerpolicy='no-referrer'>"
        if favicon else ""
    )
    clean_title = html_lib.escape(str(n.get("title", "")).replace("\n", " ").strip())
    clean_summary = html_lib.escape(str(n.get("summary", "")).replace("\n", " ").strip())
    player_name = html_lib.escape(str(n.get("player_name", "")).strip())
    franchise = html_lib.escape(str(n.get("franchise", "")).strip())
    source = html_lib.escape(str(n.get("source", "")).strip())
    pub_at = html_lib.escape(str(n.get("published_at", "")).strip())
    return (
        f"<a href='{link_attr}' target='_blank' rel='noopener noreferrer' class='telemetry-card-link'>"
        f"<div class='telemetry-news-card'>"
        f"<div class='telemetry-card-tags'>{new_badge}<span class='chip-player'>{player_name}</span><span class='chip-squad'>{franchise}</span><span class='chip-league'>{league}</span></div>"
        f"<h3 class='telemetry-card-title'>{clean_title}</h3>"
        f"<div class='telemetry-card-desc'>{clean_summary}</div>"
        f"<div class='telemetry-card-footer'>"
        f"<span class='time-tag' title='{pub_at}'>{ago}</span>"
        f"<span class='meta-dot' aria-hidden='true'>·</span>"
        f"<span class='source-tag'>{fav_html}{source}</span>"
        f"<span class='link-action'>Read story <span aria-hidden='true'>↗</span></span>"
        f"</div>"
        f"</div>"
        f"</a>"
    )
def show_small_timeline_story(n):
    """Renders one compact entry in the latest-headlines rail."""
    link = find_good_link_for_story(n)
    link_attr = html_lib.escape(link, quote=True)
    pub_ts = n.get("pub_timestamp", 0)
    ago = how_long_ago(pub_ts)
    raw_title = str(n.get("title", "")).replace("\n", " ").strip()
    headline = html_lib.escape(raw_title)
    player_name = html_lib.escape(str(n.get("player_name", "")).strip())
    return (
        f"<li class='pulse-item-dark'>"
        f"<div class='pulse-time-dark'>{ago} · {player_name}</div>"
        f"<a href='{link_attr}' target='_blank' rel='noopener noreferrer' class='pulse-headline-dark'>{headline}</a>"
        f"</li>"
    )
def show_pulse_panel(news_list):
    """Renders the whole latest-headlines rail in one HTML block."""
    items = "".join(show_small_timeline_story(n) for n in news_list[:10])
    return (
        "<div class='pulse-panel'>"
        "<h2 class='pulse-panel-title'>"
        "<span>Latest headlines</span>"
        "</h2>"
        f"<ol class='pulse-list'>{items}</ol>"
        "</div>"
    )

def show_match_card(item, status="UPCOMING", show_date=True):
    """Renders a fixture in the matchday card format.

    Live Crex fixtures carry `link`, `srh_players` and `franchises`; static
    legacy fixtures omit them and still render cleanly. `show_date=False`
    drops the date when the cards already sit under a date heading.
    """
    status = item.get("status", status) or status
    if status == "LIVE":
        status_html = "<span class='status-pill status-pill-live'>Live now</span>"
        card_extra_class = " broadcast-match-card-live"
    elif status == "COMPLETED":
        status_html = "<span class='status-pill status-pill-completed'>Final</span>"
        card_extra_class = ""
    else:
        status_html = "<span class='status-pill status-pill-upcoming'>Upcoming</span>"
        card_extra_class = ""
    meta_bits = []
    if item.get("league"):
        meta_bits.append(f"<span class='match-league'>{html_lib.escape(str(item['league']))}</span>")
    if item.get("venue"):
        meta_bits.append(f"<span class='match-venue'>{html_lib.escape(str(item['venue']))}</span>")
    if item.get("broadcast"):
        meta_bits.append(f"<span class='match-venue'>{html_lib.escape(str(item['broadcast']))}</span>")
    meta_html = " · ".join(meta_bits)
    squad = html_lib.escape(str(item.get("squad", "")))
    vs = html_lib.escape(str(item.get("vs", "")))
    match_time = html_lib.escape(str(item.get("time", "")))
    date_str = html_lib.escape(str(item.get("date_str", "")))
    players = html_lib.escape(str(item.get("players", "")))
    link_html = ""
    _link = str(item.get("link", ""))
    if _link.startswith("https://crex.com/cricket-live-score/"):
        link_attr = html_lib.escape(_link, quote=True)
        link_html = (
            f"<a href='{link_attr}' target='_blank' rel='noopener noreferrer' "
            f"class='srh-crex-link'>"
            f"Squad and live score on Crex <span aria-hidden='true'>↗</span></a>"
        )
    franchise_html = ""
    if item.get("franchises"):
        chips = "".join(
            f"<span class='chip-squad'>{html_lib.escape(str(f))}</span>"
            for f in item["franchises"]
        )
        franchise_html = f"<div class='match-franchises'>{chips}</div>"
    players_html = (
        f"<div class='match-players'><strong>Sunrisers players:</strong> {players}</div>"
        if players else ""
    )
    meta_html = (
        f"<div class='match-meta'>{meta_html}</div>"
        if meta_html else ""
    )
    when_html = (
        f"<div class='match-meta'><strong>{date_str}</strong> · {match_time}</div>"
        if show_date else
        f"<div class='match-meta'><strong>{match_time}</strong></div>"
    )
    return (
        f"<div class='broadcast-match-card{card_extra_class}'>"
        f"<div class='broadcast-match-header'>"
        f"{status_html}"
        f"<span class='match-league'>{squad}</span>"
        f"</div>"
        f"<h3 class='match-versus'>{squad} vs {vs}</h3>"
        f"{when_html}"
        f"{meta_html}"
        f"{players_html}"
        f"{franchise_html}"
        f"{link_html}"
        f"</div>"
    )

def show_match_cards(items, statuses=None):
    """Renders a date group of fixtures in a responsive two-column grid."""
    statuses = statuses or [None] * len(items)
    cards = "".join(
        show_match_card(item, status=status, show_date=False)
        for item, status in zip(items, statuses)
    )
    return f"<div class='match-card-grid'>{cards}</div>"

COUNTRY_FLAGS = {
    "India": "🇮🇳",
    "Australia": "🇦🇺",
    "South Africa": "🇿🇦",
    "England": "🏴󠁧󠁢󠁥󠁮󠁧󠁿",
    "Sri Lanka": "🇱🇰",
    "New Zealand": "🇳🇿",
    "Pakistan": "🇵🇰",
    "Bangladesh": "🇧🇩",
    "Scotland": "🏴󠁧󠁢󠁳󠁣󠁴󠁿",
}

def show_player_card(member, franchise_name=None):
    """Renders an official squad member card."""
    name = html_lib.escape(member.get("name", ""))
    role = html_lib.escape(member.get("role", "Player"))
    country = html_lib.escape(member.get("country", ""))
    notes = html_lib.escape(member.get("notes", "")) if member.get("notes") else ""
    is_captain = bool(member.get("captain", False)) or "(c)" in name.lower() or "captain" in role.lower()
    is_coach = "coach" in role.lower() or "vettori" in name.lower() or "birrell" in name.lower()
    is_wk = "(wk)" in name.lower() or "wicket-keeper" in role.lower() or "wicket-keeper" in str(member.get("role", "")).lower()

    flag = COUNTRY_FLAGS.get(member.get("country", ""), "🏏")

    card_classes = ["squad-player-card"]
    badges = []

    if is_coach:
        card_classes.append("squad-player-card-coach")
        badges.append("<span class='squad-coach-badge'>Head coach</span>")
    elif is_captain:
        card_classes.append("squad-player-card-captain")
        badges.append("<span class='squad-captain-badge'>Captain</span>")

    if is_wk:
        badges.append("<span class='squad-tag'>WK</span>")

    # Overseas detection based on franchise home country
    is_overseas = False
    f_str = str(franchise_name or "")
    if "Hyderabad" in f_str or not franchise_name:
        is_overseas = (country != "India" and not is_coach)
    elif "Eastern Cape" in f_str:
        is_overseas = (country != "South Africa" and not is_coach)
    elif "Leeds" in f_str:
        is_overseas = (country != "England" and not is_coach)

    if is_overseas:
        badges.append("<span class='squad-tag'>Overseas</span>")

    badges_html = f"<div class='srh-badge-row'>{''.join(badges)}</div>"
    notes_html = f"<span class='squad-card-note'>{notes}</span>" if notes else ""

    return (
        f"<div class='{' '.join(card_classes)}'>"
        f"  <div>"
        f"    <div class='srh-card-top'>"
        f"      {badges_html}"
        f"      <span class='squad-flag' title='{country}' aria-hidden='true'>{flag}</span>"
        f"    </div>"
        f"    <h3 class='squad-card-name'>{name}</h3>"
        f"    <div class='squad-card-role'>{role}</div>"
        f"  </div>"
        f"  <div class='squad-card-footer'>"
        f"    <span>{country}</span>"
        f"    {notes_html}"
        f"  </div>"
        f"</div>"
    )

def show_player_grid(members, franchise_name=None):
    """Renders a responsive grid of squad cards in one HTML block."""
    cards = "".join(show_player_card(m, franchise_name=franchise_name) for m in members)
    return f"<div class='srh-card-grid'>{cards}</div>"

def show_stat_cards(stats):
    """Renders a consistent stat-card grid from (value, label) pairs."""
    cells = "".join(
        f"<div class='srh-stat'><div class='srh-stat-num'>{html_lib.escape(str(value))}</div>"
        f"<div class='srh-stat-lbl'>{html_lib.escape(str(label))}</div></div>"
        for value, label in stats
    )
    return f"<div class='srh-stat-grid'>{cells}</div>"

def show_empty_state(title, message):
    """Renders a friendly, consistent empty state."""
    return (
        f"<div class='srh-empty' role='status'>"
        f"<h3>{html_lib.escape(str(title))}</h3>"
        f"<p>{html_lib.escape(str(message))}</p>"
        f"</div>"
    )

# Old names, kept so older guides still work.
get_custom_css = get_website_style
render_header_banner = show_top_part
render_next_match_hero = show_next_match_big_box
render_telemetry_metrics = show_numbers_at_top
render_featured_hero_news = show_big_story
render_telemetry_news_card = show_story_card
render_telemetry_pulse_item = show_small_timeline_story
render_broadcast_match_card = show_match_card
render_squad_member_card = show_player_card
safe_article_link = find_good_link_for_story
detect_league_badge = guess_which_league
time_ago = how_long_ago
is_new_article = is_this_story_fresh
get_favicon_url = find_tiny_website_icon
parse_fixture_datetime = read_match_date_and_time
get_fixture_status = is_match_live_now_or_later
