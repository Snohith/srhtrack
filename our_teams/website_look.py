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
    /* ── SRHXtra editorial light theme ──────────────────────────────────────
       Warm paper, crisp white surfaces, one Sunrisers orange accent.
       Deliberately flat: no backdrop-filter, no fixed wallpaper, no noise,
       no external font request. Solid surfaces keep text legible and scrolling
       cheap on every device. */
    :root {
        --paper: #F4F1EC;
        --paper-deep: #ECE7E0;
        --surface: #FFFFFF;
        --surface-warm: #FBF8F4;
        --surface-inset: #F3EFE9;
        --ink: #151210;
        --body: #3A3531;
        --muted: #6A625B;
        --faint: #6F665F;
        --line: #E6DFD7;
        --line-soft: #EFEAE4;
        --line-strong: #D6CCC2;
        --accent: #E85D1A;
        --accent-strong: #C4450C;
        --accent-ink: #A83A08;
        --accent-soft: #FFF1E7;
        --accent-tint: rgba(232, 93, 26, 0.14);
        --green: #177A45;
        --green-soft: #E8F5EE;
        --red: #C62828;
        --red-soft: #FDECEA;
        --amber: #8A5A00;
        --amber-soft: #FFF4D9;
        --r-xs: 8px;
        --r-sm: 12px;
        --r: 16px;
        --r-lg: 20px;
        --r-xl: 24px;
        --pill: 999px;
        --shadow-xs: 0 1px 2px rgba(21, 18, 16, 0.05);
        --shadow-sm: 0 1px 2px rgba(21, 18, 16, 0.04), 0 8px 20px -16px rgba(21, 18, 16, 0.22);
        --shadow-md: 0 1px 2px rgba(21, 18, 16, 0.05), 0 16px 32px -24px rgba(21, 18, 16, 0.30);
        --ease: cubic-bezier(0.2, 0.7, 0.2, 1);
        --sans: -apple-system, BlinkMacSystemFont, "SF Pro Text", "SF Pro Display", "Segoe UI Variable", "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
        --mono: ui-monospace, "SF Mono", SFMono-Regular, Menlo, Consolas, monospace;
    }

    /* ── Base & shell ─────────────────────────────────────────────────────── */
    .stApp, .stApp * { font-family: var(--sans) !important; }
    .stApp [data-testid="stIconMaterial"],
    [data-testid="stSelectboxVirtualDropdown"] [data-testid="stIconMaterial"] {
        font-family: "Material Symbols Rounded" !important;
    }
    [data-testid="stSelectboxVirtualDropdown"],
    [data-testid="stSelectboxVirtualDropdown"] * { font-family: var(--sans) !important; }
    body, .stApp {
        background-color: var(--paper) !important;
        color: var(--ink) !important;
    }
    .stApp {
        background-image: radial-gradient(960px 420px at 50% -170px, #FFE6D5 0%, rgba(255, 230, 213, 0) 72%) !important;
        background-repeat: no-repeat !important;
    }
    [data-testid="stAppViewContainer"], [data-testid="stMain"] {
        background: transparent !important;
        color: var(--ink) !important;
    }
    .stApp a { color: var(--accent-ink); }
    ::selection { background: var(--accent-tint); color: var(--ink); }
    :focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; border-radius: 6px; }
    * { scrollbar-width: thin; scrollbar-color: #C9BFB4 transparent; }
    [data-testid="stMain"]::-webkit-scrollbar,
    [data-testid="stSidebarContent"]::-webkit-scrollbar { width: 10px; height: 10px; }
    [data-testid="stMain"]::-webkit-scrollbar-track,
    [data-testid="stSidebarContent"]::-webkit-scrollbar-track { background: transparent; }
    [data-testid="stMain"]::-webkit-scrollbar-thumb,
    [data-testid="stSidebarContent"]::-webkit-scrollbar-thumb {
        background: #C9BFB4;
        border: 3px solid transparent;
        background-clip: content-box;
        border-radius: var(--pill);
    }
    #MainMenu, [data-testid="stMainMenu"], [data-testid="stAppDeployButton"],
    [data-testid="stStatusWidget"], [data-testid="stDecoration"],
    [data-testid="stToolbarActions"] { display: none !important; }
    header[data-testid="stHeader"] {
        background: transparent !important;
        pointer-events: none;
    }
    [data-testid="stToolbar"] {
        background: transparent !important;
        pointer-events: none;
    }
    [data-testid="stToolbar"] div:has(> [data-testid="stExpandSidebarButton"]) {
        margin-left: 0 !important;
    }
    [data-testid="stExpandSidebarButton"] {
        pointer-events: auto;
        display: inline-flex !important;
        align-items: center;
        justify-content: center;
        width: 40px;
        height: 40px;
        margin: 10px 0 0 14px;
        background: var(--surface) !important;
        border: 1px solid var(--line-strong) !important;
        border-radius: var(--pill) !important;
        color: var(--ink) !important;
        box-shadow: var(--shadow-xs) !important;
        cursor: pointer;
    }
    [data-testid="stExpandSidebarButton"]:hover {
        background: var(--surface-warm) !important;
        border-color: #C6BCB1 !important;
    }
    [data-testid="stExpandSidebarButton"] [data-testid="stIconMaterial"] {
        color: var(--ink) !important;
        font-size: 1.3rem !important;
    }
    .block-container {
        max-width: 74rem;
        padding: 2rem 2rem 4rem !important;
        margin: 0 auto;
    }

    /* ── Sidebar ──────────────────────────────────────────────────────────── */
    section[data-testid="stSidebar"] {
        background: var(--surface) !important;
        border-right: 1px solid var(--line) !important;
        padding: 0 !important;
    }
    section[data-testid="stSidebar"] > div,
    section[data-testid="stSidebar"] [data-testid="stSidebarContent"] {
        background: transparent !important;
        border-radius: 0 !important;
        box-shadow: none !important;
        padding: 0 !important;
    }
    section[data-testid="stSidebar"] [data-testid="stSidebarHeader"] {
        padding: 0.9rem 0.9rem 0.2rem 1.15rem !important;
        align-items: center;
        justify-content: flex-end;
        min-height: 0;
        margin-bottom: 0.2rem !important;
    }
    section[data-testid="stSidebar"] [data-testid="stLogoSpacer"] { display: none !important; }
    section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] { padding: 0.5rem 1.15rem 1.6rem !important; }
    [data-testid="stSidebarCollapseButton"] {
        display: flex !important;
        align-items: center;
        visibility: visible !important;
        opacity: 1 !important;
    }
    [data-testid="stSidebarCollapseButton"] button {
        display: inline-flex !important;
        align-items: center;
        justify-content: center;
        width: 34px;
        height: 34px;
        background: var(--surface) !important;
        border: 1px solid var(--line) !important;
        border-radius: var(--pill) !important;
        color: var(--body) !important;
        box-shadow: var(--shadow-xs) !important;
    }
    [data-testid="stSidebarCollapseButton"] button:hover {
        background: var(--surface-warm) !important;
        border-color: var(--line-strong) !important;
        color: var(--ink) !important;
    }
    [data-testid="stSidebarCollapseButton"] [data-testid="stIconMaterial"] {
        color: var(--body) !important;
        font-size: 1.25rem !important;
    }
    section[data-testid="stSidebar"] .stMarkdown,
    section[data-testid="stSidebar"] .stMarkdown p,
    section[data-testid="stSidebar"] .stMarkdown div { color: var(--body) !important; }
    section[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
    section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
        font-size: 0.75rem !important;
        line-height: 1.5 !important;
        color: var(--muted) !important;
    }
    section[data-testid="stSidebar"] hr {
        margin: 1rem 0 !important;
        border: none !important;
        border-top: 1px solid var(--line) !important;
    }
    section[data-testid="stSidebar"] code {
        background: var(--surface-inset) !important;
        border: 0 !important;
        color: var(--body) !important;
        border-radius: var(--pill) !important;
        padding: 1px 7px !important;
        font-family: var(--sans) !important;
        font-size: 0.68rem !important;
        font-weight: 600 !important;
    }
    .srh-side-brand {
        display: flex;
        align-items: center;
        gap: 0.6rem;
        font-size: 1.05rem;
        font-weight: 700;
        letter-spacing: -0.03em;
        color: var(--ink) !important;
        line-height: 1;
    }
    .srh-brand-mark {
        width: 32px;
        height: 32px;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        border-radius: 10px;
        background: var(--accent-strong);
        color: #FFFFFF;
        font-size: 0.85rem;
        font-weight: 800;
        letter-spacing: -0.04em;
        flex-shrink: 0;
        box-shadow: 0 2px 6px -2px rgba(196, 69, 12, 0.55);
    }
    .srh-side-tagline { color: var(--muted) !important; font-size: 0.75rem; margin-top: 0.4rem; }
    .srh-side-meta {
        display: grid;
        gap: 0.8rem;
        padding: 0.85rem 0.95rem;
        background: var(--surface-warm);
        border: 1px solid var(--line);
        border-radius: var(--r-sm);
    }
    .srh-side-meta-row { display: flex; flex-direction: column; gap: 0.1rem; }
    .srh-side-label {
        display: block;
        font-size: 0.66rem;
        font-weight: 700;
        letter-spacing: 0.07em;
        text-transform: uppercase;
        color: var(--muted) !important;
    }
    .srh-side-value { color: var(--ink); font-size: 0.85rem; font-weight: 600; line-height: 1.4; }

    /* ── Masthead ─────────────────────────────────────────────────────────── */
    .srh-masthead-kicker {
        display: inline-flex;
        align-items: center;
        gap: 0.5rem;
        padding: 0.34rem 0.74rem;
        margin-bottom: 1.1rem;
        border-radius: var(--pill);
        background: var(--surface);
        border: 1px solid var(--line);
        box-shadow: var(--shadow-xs);
        font-size: 0.7rem;
        font-weight: 700;
        letter-spacing: 0.09em;
        text-transform: uppercase;
        color: var(--muted);
    }
    .srh-masthead-kicker::before {
        content: '';
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background: var(--accent);
        box-shadow: 0 0 0 3px var(--accent-tint);
        flex-shrink: 0;
    }
    .srh-brand-header {
        display: flex;
        justify-content: space-between;
        align-items: flex-end;
        gap: 1.5rem;
        flex-wrap: wrap;
        padding-bottom: 0.85rem;
    }
    h1.srh-brand-title {
        font-size: clamp(2.5rem, 1.75rem + 2.6vw, 3.9rem);
        font-weight: 700;
        letter-spacing: -0.05em;
        line-height: 0.98;
        color: var(--ink);
        margin: 0;
        max-width: 18ch;
        text-wrap: balance;
    }
    .srh-brand-title .highlight { color: var(--accent-ink); }
    .srh-brand-subtitle {
        color: var(--muted);
        font-size: 1.05rem;
        line-height: 1.55;
        margin: 0.9rem 0 0;
        max-width: 58ch;
    }
    .srh-live-badge {
        display: inline-flex;
        align-items: center;
        gap: 0.5rem;
        padding: 0.42rem 0.8rem;
        border-radius: var(--pill);
        background: var(--surface);
        border: 1px solid var(--line);
        box-shadow: var(--shadow-xs);
        color: var(--muted);
        font-size: 0.74rem;
        font-weight: 600;
        white-space: nowrap;
    }
    .srh-live-pulse-dot {
        width: 7px;
        height: 7px;
        border-radius: 50%;
        background: var(--accent);
        flex-shrink: 0;
        animation: srh-pulse 2.4s ease-in-out infinite;
    }
    @keyframes srh-pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.35; }
    }

    /* ── Shared type & small bits ─────────────────────────────────────────── */
    .srh-section-title {
        font-size: 1.2rem;
        font-weight: 700;
        letter-spacing: -0.025em;
        color: var(--ink);
        margin: 0 0 0.2rem;
    }
    .srh-section-sub {
        color: var(--muted);
        font-size: 0.92rem;
        line-height: 1.55;
        margin: 0 0 1rem;
        max-width: 72ch;
    }
    .srh-section-sub a {
        color: var(--accent-ink) !important;
        font-weight: 600;
        text-decoration: underline;
        text-underline-offset: 2px;
    }
    .srh-section-sub a:hover { color: var(--accent-strong) !important; }
    .srh-date-group {
        display: flex;
        align-items: center;
        gap: 0.75rem;
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.09em;
        text-transform: uppercase;
        color: var(--muted);
        margin: 1.6rem 0 0.7rem;
    }
    .srh-date-group::after { content: ''; flex: 1; height: 1px; background: var(--line); }
    .srh-note { font-size: 0.82rem; color: var(--muted); }
    .srh-note-title {
        font-size: 0.74rem;
        font-weight: 700;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: var(--muted);
        margin: 1.2rem 0 0.7rem;
    }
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
    .srh-result-count { font-size: 0.82rem; color: var(--muted); margin: 0.3rem 0 0.85rem; }
    .srh-result-count strong { color: var(--ink); font-weight: 700; }
    .srh-active-filter {
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
        background: var(--accent-soft);
        color: var(--accent-ink);
        border-radius: var(--pill);
        padding: 0.28rem 0.72rem;
        font-size: 0.74rem;
        font-weight: 700;
        margin: 0 0 0.9rem;
    }
    .srh-active-filter span { color: var(--muted); font-weight: 600; }
    .srh-empty {
        background: var(--surface);
        border: 1px solid var(--line);
        border-radius: var(--r-lg);
        box-shadow: var(--shadow-xs);
        padding: 3rem 1.5rem;
        text-align: center;
        margin: 1rem 0;
    }
    .srh-empty h3 { font-size: 1.05rem; font-weight: 700; color: var(--ink); margin: 0 0 0.35rem; }
    .srh-empty p { font-size: 0.92rem; color: var(--muted); line-height: 1.55; margin: 0 auto; max-width: 48ch; }
    .srh-brand-title, .hero-fixture-vs, .featured-story-title, .telemetry-card-title,
    .match-versus, .squad-card-name, .pulse-panel-title, .srh-date-group,
    .srh-empty h3, .srh-note-title, .srh-section-title { padding: 0 !important; }

    /* ── Tabs: quiet segmented pill control ───────────────────────────────── */
    .stTabs [role="tablist"],
    .stTabs [data-baseweb="tab-list"] {
        display: inline-flex !important;
        align-items: center;
        gap: 3px;
        width: auto !important;
        max-width: 100%;
        align-self: flex-start;
        padding: 4px;
        background: #ECE7E0 !important;
        border: 1px solid #E1DAD1 !important;
        border-radius: var(--pill) !important;
        box-shadow: inset 0 1px 2px rgba(21, 18, 16, 0.04) !important;
        margin-bottom: 1.5rem;
        overflow-x: auto;
        scrollbar-width: none;
    }
    .stTabs [role="tablist"]::-webkit-scrollbar,
    .stTabs [data-baseweb="tab-list"]::-webkit-scrollbar { display: none; }
    .stTabs [data-baseweb="tab"],
    .stTabs [data-testid="stTab"] {
        min-height: 36px;
        padding: 0 1rem !important;
        border: 0 !important;
        border-radius: var(--pill) !important;
        background: transparent !important;
        color: var(--muted) !important;
        font-family: var(--sans) !important;
        font-size: 0.82rem !important;
        font-weight: 600 !important;
        white-space: nowrap;
        cursor: pointer;
        transition: background-color 0.16s var(--ease), color 0.16s var(--ease), box-shadow 0.16s var(--ease);
    }
    .stTabs [data-baseweb="tab"] p,
    .stTabs [data-testid="stTab"] p,
    .stTabs [data-testid="stTab"] div[data-testid="stMarkdownContainer"] {
        margin: 0 !important;
        font-family: var(--sans) !important;
        font-size: 0.82rem !important;
        font-weight: 600 !important;
        color: inherit !important;
    }
    .stTabs [data-baseweb="tab"]:hover,
    .stTabs [data-testid="stTab"]:hover { color: var(--ink) !important; }
    .stTabs [aria-selected="true"],
    .stTabs [data-testid="stTab"][data-selected="true"] {
        background: var(--ink) !important;
        color: #FFFFFF !important;
        box-shadow: 0 2px 6px -2px rgba(21, 18, 16, 0.35) !important;
    }
    .stTabs [aria-selected="true"] p,
    .stTabs [data-testid="stTab"][data-selected="true"] p { color: #FFFFFF !important; }
    .stTabs [data-baseweb="tab-border"],
    .stTabs [data-baseweb="tab-highlight"],
    .stTabs [class*="SelectionIndicator"] { display: none !important; }

    /* ── Controls: fields, dropdowns, buttons ─────────────────────────────── */
    .stApp label[data-testid="stWidgetLabel"] {
        margin-bottom: 0.32rem !important;
        line-height: 1.4 !important;
    }
    .stApp label[data-testid="stWidgetLabel"],
    .stApp label[data-testid="stWidgetLabel"] p {
        font-size: 0.8rem !important;
        font-weight: 600 !important;
        color: var(--body) !important;
        letter-spacing: 0 !important;
    }
    .stApp label[data-testid="stWidgetLabel"] p { margin: 0 !important; }

    [data-testid="stTextInputRootElement"] {
        background: var(--surface) !important;
        border: 1px solid var(--line-strong) !important;
        border-radius: var(--r-sm) !important;
        box-shadow: var(--shadow-xs) !important;
        padding: 0 0.2rem 0 0.7rem !important;
        min-height: 44px;
        transition: border-color 0.15s var(--ease), box-shadow 0.15s var(--ease);
    }
    [data-testid="stTextInputRootElement"]:hover { border-color: #C6BCB1 !important; }
    [data-testid="stTextInputRootElement"]:focus-within {
        border-color: var(--accent) !important;
        box-shadow: 0 0 0 3px var(--accent-tint) !important;
    }
    [data-testid="stTextInputRootElement"] > div:first-child,
    [data-testid="stTextInputIcon"] { color: var(--muted) !important; }
    [data-testid="stTextInputField"] {
        background: transparent !important;
        border: 0 !important;
        outline: none !important;
        box-shadow: none !important;
        color: var(--ink) !important;
        font-size: 0.94rem !important;
        font-weight: 450 !important;
        min-height: 42px !important;
        padding: 0.5rem 0.65rem !important;
    }
    [data-testid="stTextInputField"]::placeholder { color: var(--faint) !important; opacity: 1; }
    .st-key-story_search { max-width: 32rem; }

    [data-testid="stSelectbox"] .react-aria-ComboBox > div[role="group"] {
        min-height: 44px;
        background: var(--surface) !important;
        border: 1px solid var(--line-strong) !important;
        border-radius: var(--r-sm) !important;
        color: var(--ink) !important;
        box-shadow: var(--shadow-xs) !important;
        padding: 0 0.15rem 0 0 !important;
        transition: border-color 0.15s var(--ease), box-shadow 0.15s var(--ease);
    }
    [data-testid="stSelectbox"] .react-aria-ComboBox > div[role="group"]:hover { border-color: #C6BCB1 !important; }
    [data-testid="stSelectbox"] .react-aria-ComboBox > div[role="group"]:focus-within {
        border-color: var(--accent) !important;
        box-shadow: 0 0 0 3px var(--accent-tint) !important;
    }
    [data-testid="stSelectbox"] input[role="combobox"] {
        background: transparent !important;
        border: 0 !important;
        outline: none !important;
        box-shadow: none !important;
        color: var(--ink) !important;
        font-size: 0.9rem !important;
        font-weight: 500 !important;
        min-height: 42px !important;
        padding: 0.5rem 0.35rem 0.5rem 0.85rem !important;
        text-overflow: ellipsis;
    }
    [data-testid="stSelectbox"] .react-aria-ComboBox button {
        background: transparent !important;
        border: 0 !important;
        color: var(--muted) !important;
        width: 34px;
        min-width: 34px;
        height: 40px;
        border-radius: var(--r-xs) !important;
    }
    [data-testid="stSelectbox"] .react-aria-ComboBox button:hover {
        background: var(--surface-warm) !important;
        color: var(--accent-ink) !important;
    }
    [data-testid="stSelectbox"] .react-aria-ComboBox button svg { fill: var(--muted) !important; }
    [data-testid="stSelectboxVirtualDropdown"] {
        background: var(--surface) !important;
        border: 1px solid var(--line-strong) !important;
        border-radius: 14px !important;
        box-shadow: 0 14px 34px -14px rgba(21, 18, 16, 0.32), 0 2px 6px rgba(21, 18, 16, 0.06) !important;
        padding: 6px !important;
        overflow: hidden auto !important;
    }
    [data-testid="stSelectboxVirtualDropdown"] [role="listbox"] { background: transparent !important; padding: 0 !important; }
    [data-testid="stSelectboxVirtualDropdown"] [role="option"] {
        min-height: 40px;
        padding: 0 0.65rem !important;
        border-radius: 9px !important;
        color: var(--body) !important;
        font-size: 0.88rem !important;
        font-weight: 500 !important;
        transition: background-color 0.12s var(--ease), color 0.12s var(--ease);
    }
    [data-testid="stSelectboxVirtualDropdown"] [role="option"] > div { padding: 0.45rem 0.25rem !important; }
    [data-testid="stSelectboxVirtualDropdown"] [role="option"][data-focused="true"],
    [data-testid="stSelectboxVirtualDropdown"] [role="option"]:hover {
        background: var(--surface-warm) !important;
        color: var(--ink) !important;
    }
    [data-testid="stSelectboxVirtualDropdown"] [role="option"][data-selected="true"] {
        background: var(--accent-soft) !important;
        color: var(--accent-ink) !important;
        font-weight: 650 !important;
    }
    .stCheckbox input { accent-color: var(--accent-strong); }

    .stButton button, .stDownloadButton button, .stFormSubmitButton button,
    .stLinkButton a, [data-testid="stLinkButton"] a {
        display: inline-flex !important;
        align-items: center;
        justify-content: center;
        gap: 0.4rem;
        min-height: 40px;
        padding: 0 1rem !important;
        border: 1px solid var(--line-strong) !important;
        border-radius: var(--pill) !important;
        background: var(--surface) !important;
        color: var(--ink) !important;
        font-size: 0.82rem !important;
        font-weight: 600 !important;
        line-height: 1.2 !important;
        text-decoration: none !important;
        box-shadow: var(--shadow-xs) !important;
        cursor: pointer;
        transition: background-color 0.15s var(--ease), border-color 0.15s var(--ease), box-shadow 0.15s var(--ease);
    }
    .stButton button:hover, .stDownloadButton button:hover, .stFormSubmitButton button:hover,
    .stLinkButton a:hover, [data-testid="stLinkButton"] a:hover {
        background: var(--surface-warm) !important;
        border-color: #C6BCB1 !important;
        color: var(--ink) !important;
    }
    .stButton button:active, .stDownloadButton button:active, .stFormSubmitButton button:active,
    .stLinkButton a:active { background: #F0EAE3 !important; }
    .stButton button[kind="primary"], .stButton button[data-testid="stBaseButton-primary"] {
        background: var(--accent-strong) !important;
        border-color: var(--accent-strong) !important;
        color: #FFFFFF !important;
        box-shadow: 0 2px 8px -3px rgba(196, 69, 12, 0.5) !important;
    }
    .stButton button[kind="primary"]:hover, .stButton button[data-testid="stBaseButton-primary"]:hover {
        background: var(--accent-ink) !important;
        border-color: var(--accent-ink) !important;
        color: #FFFFFF !important;
    }
    .stButton button:disabled { opacity: 0.45 !important; box-shadow: none !important; cursor: not-allowed; }
    .stButton button [data-testid="stIconMaterial"],
    .stLinkButton a [data-testid="stIconMaterial"] { font-size: 1.05rem !important; }

    /* ── Streamlit content elements ───────────────────────────────────────── */
    [data-testid="stSpinner"] {
        padding-bottom: 0.85rem !important;
        background: transparent !important;
    }
    [data-testid="stSpinner"] > div {
        display: inline-flex !important;
        align-items: center;
        gap: 0.55rem !important;
        width: auto !important;
        max-width: 100%;
        padding: 0.5rem 0.95rem !important;
        background: var(--surface-warm) !important;
        border: 1px solid var(--line) !important;
        border-radius: var(--pill) !important;
        box-shadow: var(--shadow-xs) !important;
    }
    [data-testid="stSpinner"] > div > span:first-child {
        display: inline-flex !important;
        align-items: center;
    }
    [data-testid="stSpinnerIcon"] {
        width: 14px !important;
        height: 14px !important;
        border-width: 2px !important;
        border-color: var(--line-strong) !important;
        border-top-color: var(--accent-strong) !important;
    }
    [data-testid="stSpinner"] [data-testid="stMarkdownContainer"] p {
        margin: 0 !important;
        font-size: 0.8rem !important;
        font-weight: 500 !important;
        line-height: 1.4 !important;
        color: var(--muted) !important;
    }
    [data-testid="stSpinner"] [data-testid="stMarkdownContainer"] code {
        padding: 0 !important;
        background: transparent !important;
        border: 0 !important;
        border-radius: 0 !important;
        font-family: var(--mono) !important;
        font-size: 0.76rem !important;
        color: var(--accent-ink) !important;
    }
    [data-testid="stAlert"] { border-radius: var(--r-sm) !important; }
    [data-testid="stAlertContainer"] {
        display: block;
        padding: 0.85rem 1rem !important;
        border: 1px solid var(--line) !important;
        border-left-width: 3px !important;
        border-radius: var(--r-sm) !important;
        background: var(--surface-warm) !important;
        color: var(--body) !important;
        box-shadow: none !important;
    }
    [data-testid="stAlertContainer"] [data-testid="stMarkdownContainer"] p {
        margin: 0 !important;
        font-size: 0.88rem !important;
        font-weight: 500 !important;
        line-height: 1.55 !important;
        color: inherit !important;
    }
    [data-testid="stAlert"]:has([data-testid="stAlertContentInfo"]) [data-testid="stAlertContainer"] {
        background: var(--accent-soft) !important;
        border-color: #F6D3BA !important;
        border-left-color: var(--accent-strong) !important;
        color: var(--accent-ink) !important;
    }
    [data-testid="stAlert"]:has([data-testid="stAlertContentWarning"]) [data-testid="stAlertContainer"] {
        background: #FFF8E8 !important;
        border-color: #F1D9A8 !important;
        border-left-color: #B87900 !important;
        color: #6F4500 !important;
    }
    [data-testid="stAlert"]:has([data-testid="stAlertContentSuccess"]) [data-testid="stAlertContainer"] {
        background: #EDF7F1 !important;
        border-color: #BFE3CF !important;
        border-left-color: #1F8A52 !important;
        color: #145C35 !important;
    }
    [data-testid="stAlert"]:has([data-testid="stAlertContentError"]) [data-testid="stAlertContainer"] {
        background: #FDF0EF !important;
        border-color: #F1C4BF !important;
        border-left-color: #C62828 !important;
        color: #8E1F1A !important;
    }

    [data-testid="stCaptionContainer"],
    [data-testid="stCaptionContainer"] p {
        font-size: 0.78rem !important;
        font-weight: 400 !important;
        line-height: 1.5 !important;
        color: var(--muted) !important;
        overflow-wrap: anywhere;
    }
    [data-testid="stCaptionContainer"] p { margin: 0 !important; }

    [data-testid="stExpander"] details,
    section[data-testid="stSidebar"] details {
        border: 1px solid var(--line) !important;
        border-radius: var(--r-sm) !important;
        background: var(--surface-warm) !important;
        overflow: hidden;
        transition: border-color 0.15s var(--ease);
    }
    [data-testid="stExpander"] details:hover,
    section[data-testid="stSidebar"] details:hover { border-color: var(--line-strong) !important; }
    [data-testid="stExpander"] summary,
    section[data-testid="stSidebar"] details summary {
        padding: 0.62rem 0.85rem !important;
        font-size: 0.84rem !important;
        font-weight: 600 !important;
        color: var(--body) !important;
        cursor: pointer;
    }
    [data-testid="stExpander"] summary [data-testid="stMarkdownContainer"],
    [data-testid="stExpander"] summary [data-testid="stMarkdownContainer"] p,
    section[data-testid="stSidebar"] details summary [data-testid="stMarkdownContainer"],
    section[data-testid="stSidebar"] details summary [data-testid="stMarkdownContainer"] p {
        margin: 0 !important;
        font-size: 0.84rem !important;
        font-weight: 600 !important;
        color: inherit !important;
    }
    [data-testid="stExpander"] summary:hover,
    section[data-testid="stSidebar"] details summary:hover { color: var(--accent-ink) !important; }
    [data-testid="stExpander"] [data-testid="stExpanderDetails"] { padding: 0.2rem 0.85rem 0.9rem !important; }
    section[data-testid="stSidebar"] [data-testid="stExpanderDetails"] { padding: 0.15rem 0.8rem 0.85rem !important; }

    [data-testid="stCode"] { background: transparent !important; border-radius: var(--r-sm) !important; }
    [data-testid="stCode"] pre,
    .stCode pre, [data-testid="stCodeUnhighlighted"] pre, [data-testid="stCodeUnhighlighted"] {
        background: var(--surface-warm) !important;
        border: 1px solid var(--line) !important;
        border-radius: var(--r-sm) !important;
        padding: 0.9rem 3rem 0.9rem 1rem !important;
        margin: 0 !important;
        box-shadow: none !important;
        overflow: visible !important;
    }
    [data-testid="stCode"] code,
    .stCode code, [data-testid="stCodeUnhighlighted"] code {
        padding: 0 !important;
        font-size: 0.94rem !important;
        font-weight: 450 !important;
        line-height: 1.6 !important;
        color: var(--ink) !important;
        white-space: pre-wrap !important;
        word-break: break-word !important;
        overflow-wrap: anywhere !important;
        background: transparent !important;
    }

    /* Draft cards from st.container(border=True) */
    [data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"] {
        gap: 0.7rem !important;
        padding: 1.3rem 1.4rem !important;
        background: var(--surface) !important;
        border: 1px solid var(--line) !important;
        border-radius: var(--r-lg) !important;
        box-shadow: var(--shadow-xs) !important;
        transition: border-color 0.16s var(--ease), box-shadow 0.16s var(--ease);
    }
    [data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"]:hover {
        border-color: var(--line-strong) !important;
        box-shadow: var(--shadow-sm) !important;
    }
    [data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"] [data-testid="stMarkdownContainer"] p {
        overflow-wrap: anywhere;
    }
    [data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:first-child [data-testid="stMarkdownContainer"] p,
    [data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"] > [data-testid="stElementContainer"]:first-child [data-testid="stMarkdownContainer"] strong {
        margin: 0 !important;
        font-size: 1.04rem !important;
        font-weight: 700 !important;
        line-height: 1.4 !important;
        letter-spacing: -0.015em !important;
        color: var(--ink) !important;
    }
    /* Draft action rows: hide empty spacer columns, keep buttons to a sane width. */
    [data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"] [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:has(> [data-testid="stVerticalBlock"]:empty) {
        display: none !important;
    }
    [data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"] [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
        flex: 1 1 0 !important;
        width: auto !important;
        min-width: 0 !important;
        max-width: 340px !important;
    }
    [data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"] [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] > [data-testid="stVerticalBlock"] {
        height: auto !important;
    }

    /* ── Coverage strip ───────────────────────────────────────────────────── */
    .telemetry-strip {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        background: var(--surface);
        border: 1px solid var(--line);
        border-radius: var(--r-lg);
        box-shadow: var(--shadow-sm);
        margin: 1.5rem 0 1.55rem;
        overflow: hidden;
    }
    .telemetry-metric-pill {
        display: flex;
        flex-direction: column;
        gap: 0.12rem;
        padding: 1rem 1.2rem;
        border-left: 1px solid var(--line-soft);
        min-width: 0;
    }
    .telemetry-metric-pill:first-child { border-left: 0; }
    .telemetry-metric-num {
        font-size: 1.6rem;
        font-weight: 700;
        line-height: 1.1;
        letter-spacing: -0.04em;
        color: var(--ink);
        font-variant-numeric: tabular-nums;
    }
    .telemetry-metric-lbl {
        font-size: 0.68rem;
        font-weight: 700;
        letter-spacing: 0.07em;
        text-transform: uppercase;
        color: var(--muted);
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }

    /* ── Matchday hero ────────────────────────────────────────────────────── */
    .hero-fixture-card {
        position: relative;
        overflow: hidden;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 1.5rem;
        background:
            radial-gradient(120% 160% at 100% 0%, rgba(232, 93, 26, 0.58) 0%, rgba(232, 93, 26, 0) 56%),
            linear-gradient(135deg, #1A1412 0%, #241713 55%, #2E1810 100%);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: var(--r-xl);
        padding: 1.75rem;
        margin: 1.25rem 0 1rem;
        box-shadow: 0 18px 36px -26px rgba(26, 18, 12, 0.65);
    }
    .hero-fixture-card-live { border-color: rgba(255, 107, 97, 0.35); }
    .hero-fixture-left { flex: 1 1 280px; min-width: 0; position: relative; z-index: 1; }
    .hero-fixture-tag {
        display: inline-flex;
        align-items: center;
        gap: 0.45rem;
        padding: 0.28rem 0.7rem;
        margin-bottom: 0.8rem;
        border-radius: var(--pill);
        background: rgba(255, 255, 255, 0.10);
        border: 1px solid rgba(255, 255, 255, 0.16);
        color: #FFFFFF;
        font-size: 0.68rem;
        font-weight: 700;
        letter-spacing: 0.07em;
        text-transform: uppercase;
    }
    .hero-fixture-tag::before {
        content: '';
        width: 6px;
        height: 6px;
        border-radius: 50%;
        background: #FF8A4C;
        flex-shrink: 0;
    }
    .hero-fixture-tag-live::before { background: #FF6B61; animation: srh-pulse 2.2s ease-in-out infinite; }
    h2.hero-fixture-vs {
        font-size: clamp(1.85rem, 1.35rem + 1.5vw, 2.65rem);
        font-weight: 700;
        letter-spacing: -0.04em;
        line-height: 1.06;
        color: #FFFFFF;
        margin: 0 0 0.65rem;
    }
    .hero-fixture-details {
        display: flex;
        flex-wrap: wrap;
        gap: 0.3rem 1.1rem;
        font-size: 0.875rem;
        line-height: 1.5;
        color: rgba(255, 255, 255, 0.78);
    }
    .hero-fixture-details strong { color: #FFFFFF; font-weight: 600; }
    .hero-fixture-card .srh-crex-link {
        display: inline-flex;
        align-items: center;
        gap: 0.35rem;
        margin-top: 0.9rem;
        padding: 0.42rem 0.85rem;
        border-radius: var(--pill);
        background: #FFFFFF;
        color: #1A1412 !important;
        font-size: 0.8rem;
        font-weight: 600;
        text-decoration: none !important;
    }
    .hero-fixture-card .srh-crex-link:hover { background: var(--accent-soft); text-decoration: none !important; }
    .hero-fixture-right {
        position: relative;
        z-index: 1;
        text-align: left;
        padding: 1rem 1.25rem;
        border-radius: var(--r);
        background: rgba(255, 255, 255, 0.08);
        border: 1px solid rgba(255, 255, 255, 0.14);
        min-width: min(100%, 190px);
    }
    .hero-countdown-val {
        display: flex;
        align-items: center;
        gap: 0.55rem;
        font-size: 1.7rem;
        font-weight: 700;
        letter-spacing: -0.03em;
        line-height: 1.1;
        color: #FFFFFF;
        font-variant-numeric: tabular-nums;
    }
    .hero-countdown-val::before {
        content: '';
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: #FF8A4C;
        flex-shrink: 0;
    }
    .hero-countdown-val-live::before { background: #FF6B61; animation: srh-pulse 2.2s ease-in-out infinite; }
    .hero-countdown-lbl { margin-top: 0.3rem; font-size: 0.75rem; font-weight: 500; color: rgba(255, 255, 255, 0.72); }

    /* ── Stat cards ───────────────────────────────────────────────────────── */
    .srh-stat-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
        gap: 0.75rem;
        margin: 1rem 0 1.4rem;
    }
    .srh-stat {
        background: var(--surface);
        border: 1px solid var(--line);
        border-radius: var(--r);
        padding: 1rem 1.1rem;
        box-shadow: var(--shadow-xs);
        min-width: 0;
    }
    .srh-stat-num {
        font-size: 1.5rem;
        font-weight: 700;
        line-height: 1.1;
        letter-spacing: -0.04em;
        color: var(--ink);
        font-variant-numeric: tabular-nums;
        overflow-wrap: anywhere;
    }
    .srh-stat.is-info .srh-stat-num {
        font-size: 0.94rem;
        font-weight: 650;
        line-height: 1.35;
        letter-spacing: -0.01em;
    }
    .srh-stat-lbl {
        margin-top: 0.22rem;
        font-size: 0.74rem;
        font-weight: 500;
        color: var(--muted);
        line-height: 1.4;
    }

    /* ── Featured story ───────────────────────────────────────────────────── */
    a.featured-story-link {
        display: block;
        color: inherit !important;
        text-decoration: none !important;
        margin-bottom: 0.85rem;
        border-radius: var(--r-lg);
    }
    a.featured-story-link:focus-visible { outline: 2px solid var(--accent); outline-offset: 3px; }
    .featured-story-card {
        position: relative;
        background: linear-gradient(135deg, #FFFFFF 0%, #FFF8F2 100%);
        border: 1px solid var(--line);
        border-top: 3px solid var(--accent);
        border-radius: var(--r-lg);
        padding: 1.65rem;
        box-shadow: var(--shadow-sm);
        transition: border-color 0.18s var(--ease), box-shadow 0.18s var(--ease);
    }
    a.featured-story-link:hover .featured-story-card {
        border-color: var(--line-strong);
        border-top-color: var(--accent-strong);
        box-shadow: var(--shadow-md);
    }
    .featured-badge-bar { display: flex; flex-wrap: wrap; align-items: center; gap: 0.4rem; margin-bottom: 0.85rem; }
    h2.featured-story-title {
        font-size: clamp(1.5rem, 1.25rem + 0.85vw, 2rem);
        font-weight: 700;
        letter-spacing: -0.035em;
        line-height: 1.2;
        color: var(--ink);
        margin: 0 0 0.55rem;
        display: -webkit-box;
        -webkit-line-clamp: 4;
        -webkit-box-orient: vertical;
        overflow: hidden;
    }
    a.featured-story-link:hover h2.featured-story-title { color: var(--accent-ink); }
    .featured-story-desc {
        color: var(--body);
        font-size: 0.95rem;
        line-height: 1.6;
        margin: 0 0 1.05rem;
        display: -webkit-box !important;
        -webkit-line-clamp: 3;
        -webkit-box-orient: vertical;
        overflow: hidden !important;
    }
    .featured-story-footer {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 0.35rem 0.75rem;
        border-top: 1px solid var(--line-soft);
        padding-top: 0.8rem;
        font-size: 0.75rem;
        font-weight: 500;
        color: var(--muted);
    }
    .featured-story-desc:empty, .telemetry-card-desc:empty { display: none !important; }

    /* ── Story feed ───────────────────────────────────────────────────────── */
    a.telemetry-card-link {
        display: block;
        color: inherit !important;
        text-decoration: none !important;
        margin-bottom: 0.65rem;
        border-radius: var(--r);
    }
    a.telemetry-card-link:focus-visible { outline: 2px solid var(--accent); outline-offset: 3px; }
    .telemetry-news-card {
        background: var(--surface);
        border: 1px solid var(--line);
        border-radius: var(--r);
        padding: 1.1rem 1.25rem;
        box-shadow: var(--shadow-xs);
        transition: border-color 0.16s var(--ease), box-shadow 0.16s var(--ease), background-color 0.16s var(--ease);
    }
    a.telemetry-card-link:hover .telemetry-news-card {
        background: #FFFEFC;
        border-color: var(--line-strong);
        box-shadow: var(--shadow-sm);
    }
    .telemetry-card-tags { display: flex; flex-wrap: wrap; align-items: center; gap: 0.35rem; margin-bottom: 0.55rem; }
    .chip-player, .chip-squad, .chip-league, .chip-new, .badge-hero-top,
    .status-pill, .squad-coach-badge, .squad-captain-badge, .squad-tag {
        display: inline-flex;
        align-items: center;
        gap: 0.35rem;
        padding: 0.24rem 0.58rem;
        border-radius: var(--pill);
        font-size: 0.68rem;
        font-weight: 600;
        line-height: 1.25;
        white-space: nowrap;
    }
    .badge-hero-top {
        background: var(--ink);
        color: #FFFFFF;
        letter-spacing: 0.07em;
        text-transform: uppercase;
        font-size: 0.64rem;
        font-weight: 700;
    }
    .badge-hero-top::before { content: ''; width: 5px; height: 5px; border-radius: 50%; background: #FF8A4C; }
    .chip-player { background: var(--accent-soft); color: var(--accent-ink); }
    .chip-squad, .chip-league { background: var(--surface-inset); color: var(--body); }
    .chip-new { background: var(--red-soft); color: var(--red); font-weight: 700; }
    .chip-new::before { content: ''; width: 5px; height: 5px; border-radius: 50%; background: currentColor; }
    h3.telemetry-card-title {
        font-size: 1.06rem;
        font-weight: 600;
        letter-spacing: -0.02em;
        line-height: 1.38;
        color: var(--ink);
        margin: 0 0 0.3rem;
    }
    a.telemetry-card-link:hover h3.telemetry-card-title { color: var(--accent-ink); }
    .telemetry-card-desc {
        color: var(--muted);
        font-size: 0.875rem;
        line-height: 1.55;
        margin: 0 0 0.75rem;
        display: -webkit-box !important;
        -webkit-line-clamp: 2;
        -webkit-box-orient: vertical;
        overflow: hidden !important;
    }
    .telemetry-card-footer {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 0.35rem 0.75rem;
        border-top: 1px solid var(--line-soft);
        padding-top: 0.65rem;
        font-size: 0.75rem;
        font-weight: 500;
        color: var(--muted);
    }
    .source-tag { display: inline-flex; align-items: center; gap: 5px; min-width: 0; color: var(--muted); font-weight: 500; }
    .time-tag { color: var(--faint); font-weight: 500; white-space: nowrap; font-variant-numeric: tabular-nums; }
    .meta-dot { color: var(--line-strong); }
    .link-action {
        margin-left: auto;
        padding-left: 0.75rem;
        border-left: 1px solid var(--line-soft);
        color: var(--faint);
        font-size: 0.73rem;
        font-weight: 600;
        white-space: nowrap;
    }
    .featured-story-footer .link-action { color: var(--accent-ink); border-left-color: var(--line); }
    a.telemetry-card-link:hover .link-action { color: var(--accent-ink); }
    .source-fav-icon {
        width: 16px;
        height: 16px;
        border-radius: 4px;
        margin-right: 0;
        vertical-align: -3px;
        display: inline-block;
        flex-shrink: 0;
    }

    /* ── Latest headlines rail ────────────────────────────────────────────── */
    .pulse-panel {
        position: sticky;
        top: 1rem;
        max-height: calc(100vh - 2rem);
        overflow-y: auto;
        overscroll-behavior: contain;
        background: var(--surface);
        border: 1px solid var(--line);
        border-radius: var(--r-lg);
        padding: 1.15rem 1.2rem;
        box-shadow: var(--shadow-sm);
    }
    h2.pulse-panel-title {
        display: flex;
        align-items: center;
        gap: 0.5rem;
        margin: 0 0 1rem;
        font-size: 0.72rem;
        font-weight: 700;
        letter-spacing: 0.09em;
        text-transform: uppercase;
        color: var(--ink);
    }
    h2.pulse-panel-title::before {
        content: '';
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: var(--accent);
        flex-shrink: 0;
    }
    ol.pulse-list { list-style: none; margin: 0; padding: 0; }
    .pulse-item-dark { margin: 0; padding: 0 0 0.85rem; margin-bottom: 0.85rem; border-bottom: 1px solid var(--line-soft); }
    .pulse-item-dark:last-child { margin-bottom: 0; padding-bottom: 0; border-bottom: 0; }
    .pulse-time-dark {
        margin-bottom: 0.25rem;
        font-size: 0.66rem;
        font-weight: 700;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        color: var(--faint);
        font-variant-numeric: tabular-nums;
    }
    .pulse-panel a.pulse-headline-dark {
        display: -webkit-box;
        -webkit-line-clamp: 3;
        -webkit-box-orient: vertical;
        overflow: hidden;
        color: var(--ink) !important;
        font-size: 0.86rem;
        font-weight: 550;
        line-height: 1.42;
        text-decoration: none !important;
    }
    .pulse-panel a.pulse-headline-dark:hover { color: var(--accent-ink) !important; }

    /* ── Match cards ──────────────────────────────────────────────────────── */
    .match-card-grid {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 0.8rem;
        margin-bottom: 0.5rem;
    }
    .broadcast-match-card {
        display: flex;
        flex-direction: column;
        background: var(--surface);
        border: 1px solid var(--line);
        border-radius: var(--r);
        padding: 1.15rem 1.25rem;
        box-shadow: var(--shadow-xs);
        transition: border-color 0.16s var(--ease), box-shadow 0.16s var(--ease);
    }
    .match-card-grid .broadcast-match-card { height: 100%; margin-bottom: 0; }
    .broadcast-match-card:hover { border-color: var(--line-strong); box-shadow: var(--shadow-sm); }
    .broadcast-match-card-live {
        border-left: 3px solid var(--red);
        background: #FFFCFB;
    }
    .broadcast-match-header { display: flex; align-items: center; gap: 0.5rem; flex-wrap: wrap; margin-bottom: 0.55rem; }
    .status-pill::before { content: ''; width: 6px; height: 6px; border-radius: 50%; background: currentColor; }
    .status-pill-live { background: var(--red-soft); color: var(--red); }
    .status-pill-live::before { animation: srh-pulse 2.2s ease-in-out infinite; }
    .status-pill-upcoming { background: var(--surface-inset); color: var(--muted); }
    .status-pill-completed { background: #F1EEEB; color: var(--faint); }
    h3.match-versus {
        font-size: 1.14rem;
        font-weight: 700;
        letter-spacing: -0.025em;
        line-height: 1.35;
        color: var(--ink);
        margin: 0 0 0.4rem;
    }
    .match-meta { color: var(--muted); font-size: 0.8rem; font-weight: 400; line-height: 1.55; }
    .match-meta strong { color: var(--body); font-weight: 600; }
    .match-players { color: var(--body); font-size: 0.8rem; line-height: 1.55; margin-top: 0.4rem; }
    .match-players strong { color: var(--ink); font-weight: 600; }
    .match-franchises { display: flex; flex-wrap: wrap; gap: 0.35rem; margin-top: 0.55rem; }
    .match-league { font-size: 0.74rem; font-weight: 600; color: var(--muted); }
    .match-venue { font-size: 0.74rem; color: var(--faint); }
    .srh-crex-link {
        display: inline-block;
        margin-top: 0.65rem;
        color: var(--accent-ink) !important;
        font-size: 0.82rem;
        font-weight: 600;
        text-decoration: none !important;
    }
    .srh-crex-link:hover { color: var(--accent-strong) !important; text-decoration: underline !important; text-underline-offset: 2px; }
    .broadcast-match-card .srh-crex-link { margin-top: auto; padding-top: 0.65rem; }

    /* ── Squad directory ──────────────────────────────────────────────────── */
    .srh-card-grid {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
        gap: 0.8rem;
        margin-bottom: 0.5rem;
    }
    .squad-player-card {
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        min-height: 128px;
        background: var(--surface);
        border: 1px solid var(--line);
        border-radius: var(--r);
        padding: 1rem 1.05rem;
        box-shadow: var(--shadow-xs);
        transition: border-color 0.16s var(--ease), box-shadow 0.16s var(--ease);
    }
    .squad-player-card:hover { border-color: var(--line-strong); box-shadow: var(--shadow-sm); }
    .srh-card-top { display: flex; justify-content: space-between; align-items: flex-start; gap: 0.4rem; margin-bottom: 0.55rem; }
    .srh-badge-row { display: flex; flex-wrap: wrap; gap: 0.3rem; }
    .squad-flag { font-size: 1.05rem; line-height: 1; flex-shrink: 0; }
    .squad-coach-badge { background: var(--accent-soft); color: var(--accent-ink); font-weight: 700; }
    .squad-captain-badge { background: var(--amber-soft); color: var(--amber); font-weight: 700; }
    .squad-tag { background: var(--surface-inset); color: var(--muted); font-weight: 600; }
    h3.squad-card-name { font-size: 1rem; font-weight: 700; letter-spacing: -0.02em; color: var(--ink); margin: 0 0 0.15rem; }
    .squad-card-role { font-size: 0.8rem; color: var(--muted); line-height: 1.45; }
    .squad-card-footer {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 0.5rem;
        border-top: 1px solid var(--line-soft);
        padding-top: 0.55rem;
        margin-top: 0.85rem;
        font-size: 0.73rem;
        color: var(--faint);
    }
    .squad-card-note { color: var(--accent-ink); font-size: 0.73rem; font-weight: 600; }

    /* ── Loading state ────────────────────────────────────────────────────── */
    [data-testid="stSkeleton"], [data-testid="stSkeletonElement"] {
        border-radius: var(--r) !important;
        background: var(--surface-inset) !important;
    }

    /* ── Responsive ───────────────────────────────────────────────────────── */
    @media (max-width: 1024px) {
        .block-container { padding: 1.5rem 1.25rem 3rem !important; }
    }
    @media (max-width: 900px) {
        .block-container { padding: 1.25rem 1rem 2.75rem !important; }
        h1.srh-brand-title { max-width: 100%; }
        .srh-brand-header { gap: 1rem; }
        .hero-fixture-card { padding: 1.4rem; align-items: flex-start; }
        .hero-fixture-right { width: 100%; }
        .pulse-panel { position: static; max-height: none; overflow: visible; }
        [data-testid="stHorizontalBlock"] { flex-wrap: wrap !important; gap: 0.75rem !important; }
        [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
            flex: 1 1 100% !important;
            width: 100% !important;
            min-width: 0 !important;
        }
        [data-testid="stColumn"]:has(.pulse-panel) { display: none !important; }
        /* Squads filters: two selects share a row, search gets the full row below. */
        [data-testid="stHorizontalBlock"]:has(.stSelectbox):not(:has(.pulse-panel)) {
            display: grid !important;
            grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
            gap: 0.75rem !important;
        }
        [data-testid="stHorizontalBlock"]:has(.stSelectbox):not(:has(.pulse-panel)) > [data-testid="stColumn"] {
            flex: none !important;
            width: auto !important;
            min-width: 0 !important;
            max-width: none !important;
        }
        [data-testid="stHorizontalBlock"]:has(.stSelectbox):not(:has(.pulse-panel)) > [data-testid="stColumn"]:has(.stTextInput) {
            grid-column: 1 / -1;
        }
        /* Draft action rows: two-up grid instead of four tall stacked buttons. */
        [data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"] [data-testid="stHorizontalBlock"] {
            display: grid !important;
            grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)) !important;
            gap: 0.5rem !important;
        }
        [data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"] [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] {
            flex: none !important;
            width: auto !important;
            min-width: 0 !important;
            max-width: none !important;
        }
        .srh-stat-grid:has(> .srh-stat:nth-child(3):last-child) { grid-template-columns: repeat(3, minmax(0, 1fr)); }
        .srh-card-grid { grid-template-columns: repeat(auto-fill, minmax(210px, 1fr)); }
        .match-card-grid { grid-template-columns: 1fr; }
        .featured-story-card { padding: 1.35rem; }
        .link-action { margin-left: 0; padding-left: 0; border-left: 0; }
    }
    @media (max-width: 768px) {
        .block-container { padding-top: 3.5rem !important; }
    }
    @media (max-width: 640px) {
        .block-container { padding: 3.5rem 0.85rem 2.5rem !important; }
        .srh-brand-title { font-size: clamp(2.15rem, 11vw, 2.8rem) !important; }
        .srh-brand-subtitle { font-size: 0.95rem; }
        .srh-masthead-kicker { font-size: 0.64rem; letter-spacing: 0.07em; }
        .telemetry-strip { grid-template-columns: repeat(2, minmax(0, 1fr)); }
        .telemetry-metric-pill { padding: 0.85rem 1rem; }
        .telemetry-metric-pill:nth-child(3) { border-left: 0; }
        .telemetry-metric-pill:nth-child(n+3) { border-top: 1px solid var(--line-soft); }
        .telemetry-metric-num { font-size: 1.4rem; }
        .hero-fixture-card { padding: 1.2rem; border-radius: var(--r-lg); gap: 1rem; }
        .hero-fixture-right { padding: 0.85rem 1rem; }
        .hero-countdown-val { font-size: 1.45rem; }
        .featured-story-card { padding: 1.2rem; }
        h2.featured-story-title { font-size: 1.35rem; }
        .telemetry-news-card { padding: 1rem 1.05rem; }
        h3.telemetry-card-title { font-size: 1rem; }
        .srh-stat-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 0.6rem; }
        .srh-stat-grid:has(> .srh-stat:nth-child(3):last-child) {
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 0.5rem;
        }
        .srh-stat-grid:has(> .srh-stat:nth-child(3):last-child) .srh-stat { padding: 0.85rem 0.75rem; }
        .srh-stat-grid:has(> .srh-stat:nth-child(3):last-child) .srh-stat-num { font-size: 1.4rem; }
        .srh-card-grid { grid-template-columns: 1fr; }
        .match-card-grid { grid-template-columns: 1fr; }
        .broadcast-match-card { padding: 1rem; }
        .match-meta, .match-players { font-size: 0.78rem; }
        [data-testid="stHorizontalBlock"]:has(.stSelectbox):not(:has(.pulse-panel)) {
            grid-template-columns: 1fr !important;
            gap: 0.65rem !important;
        }
        [data-testid="stHorizontalBlock"]:has(.stSelectbox):not(:has(.pulse-panel)) > [data-testid="stColumn"] {
            width: 100% !important;
        }
        /* Four tabs become a 2×2 touch-friendly segmented grid. */
        .stTabs [role="tablist"] {
            display: grid !important;
            grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
            width: 100% !important;
            gap: 4px !important;
            padding: 4px !important;
            border-radius: 18px !important;
            overflow: visible !important;
        }
        .stTabs [data-baseweb="tab"], .stTabs [data-testid="stTab"] {
            justify-content: center;
            min-height: 38px;
            padding: 0 0.5rem !important;
            border-radius: 14px !important;
            font-size: 0.8rem !important;
        }
        .stTabs [role="tab"] p, .stTabs [role="tab"] [data-testid="stMarkdownContainer"] { font-size: 0.8rem !important; }
        .st-key-story_search { max-width: 100%; }
        /* Keep form controls at 16px on phones so iOS does not zoom on focus. */
        [data-testid="stTextInputField"], [data-testid="stSelectbox"] input[role="combobox"] { font-size: 16px !important; }
        [data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"] { padding: 1.1rem 1rem !important; }
        .stButton button, .stLinkButton a, [data-testid="stLinkButton"] a { padding: 0 0.75rem !important; font-size: 0.8rem !important; }
        .featured-story-footer .meta-dot,
        .telemetry-card-footer .meta-dot { display: none; }
        .link-action { margin-left: auto; }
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
        .hero-fixture-tag-live::before,
        .status-pill-live::before { animation: none !important; }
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
