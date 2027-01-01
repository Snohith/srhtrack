"""Curated @City_Xtra style patterns, rendered into the drafting prompt.

Each group captures a post shape seen repeatedly on the public @City_Xtra
timeline (official announcements, transfer reports, press quotes, injury
updates, lineups, fixtures, stats, milestones, #OnThisDay posts and lists).
Football names are replaced with placeholders so the prompt teaches structure
and pacing without leaking Manchester City vocabulary into Sunrisers drafts.
"""
from __future__ import annotations

STYLE_PATTERNS_VERSION = "ct-patterns-2026-12"

# Placeholders are slots, not facts. #{Team} is the inline team hashtag
# (#SRH / #SEC / #SunrisersLeeds); {Team2}, {Team3} and {Opponent} are other
# teams; {Player}, {HeadCoach}, {Competition}, {N}, {year}, {quote} and the
# other named slots come from the supplied material. Every pattern is a shape
# only: the article decides which slots exist, and unsupported slots are omitted.
STYLE_PATTERN_GROUPS = (
    {
        "id": "breaking_transfer",
        "when": "Reported signing, sale, trade, bid, agreement or contract development from a named reporter. Use BREAKING: only for a genuinely significant fresh development.",
        "patterns": (
            "BREAKING: #{Team} have reached an agreement with {Team2} to sign {Player}.",
            "BREAKING: #{Team} and {Team2} have reached a full agreement for {Player} in a deal worth {fee}.",
            "BREAKING: A verbal agreement is now in place between #{Team} and {Team2} over a {fee} fee for {Player}.",
            "BREAKING: #{Team} have now reached a verbal agreement over personal terms with {Player}. Negotiations with {Team2} are ongoing.",
            "BREAKING: #{Team} are now set to close a deal for {Player} after {outgoing move}. An agreement on personal terms was reached days ago.",
            "BREAKING: {Player} has reached a financial agreement with #{Team}.",
            "BREAKING: #{Team} have told {Player} he can leave, and talks with {Team2} continue.",
            "BREAKING: {Team2} and {Team3} are monitoring {Player}, but the {Role} prioritises staying at #{Team}.",
        ),
    },
    {
        "id": "official_contract",
        "when": "Team or league has formally confirmed a contract, extension, signing or academy deal.",
        "patterns": (
            "OFFICIAL: {Player} has signed a new {length} #{Team} contract until {year}.",
            "OFFICIAL: {Player} has signed a {length} contract at #{Team}.",
            "OFFICIAL: {Player} has signed a new #{Team} contract until {year}.",
            "OFFICIAL: {Player} has signed a {length} #{Team} contract until {year}, subject to {condition}.",
            "OFFICIAL: {Player} has signed a {length} contract extension to remain at #{Team} until {year}.",
            "OFFICIAL: {Player} ({age}) has signed a first senior contract with #{Team}, the {Role} has announced.",
            "OFFICIAL: #{Team} have confirmed the signing of {Player} on a {length} deal.",
        ),
    },
    {
        "id": "official_award_lineup_fixture",
        "when": "Officially confirmed awards, nominations, Playing XIs, draws or fixtures.",
        "patterns": (
            "OFFICIAL: {Player} has been voted #{Team} Player of the Month for {Month}.",
            "OFFICIAL: {Player} has been named #{Team} Player of the Match vs {Opponent}.",
            "OFFICIAL: {Player} vs {Opponent} has been named #{Team} {Award} of the Month for {Month}.",
            "OFFICIAL: {A}, {B}, and {C} have been nominated for #{Team}'s {Month} Player of the Month award.",
            "OFFICIAL: #{Team} Playing XI vs {Opponent}: {lineup}.",
            "OFFICIAL: #{Team} will face {Opponent} in the #{Competition} {round}.",
            "BREAKING: #{Team} will face {Opponent} in the #{Competition} {round}, with the first match at {Venue}.",
        ),
    },
    {
        "id": "press_quote",
        "when": "Head coach, player or official has spoken. CT usually keeps context and quote on one line instead of a two-paragraph quote card.",
        "patterns": (
            '{HeadCoach} on #{Team} {topic}: "{quote}"',
            '{HeadCoach} on facing {Opponent}: "{quote}"',
            '{HeadCoach} has confirmed {fact}. {Surname}: "{quote}"',
            '{HeadCoach} has confirmed {fact}, with "{short quote}" in {context}.',
            '{Player} on {topic}: "{quote}"',
            '{Subject} has revealed {fact}. {Surname}: "{quote}"',
        ),
    },
    {
        "id": "injury_fitness",
        "when": "Injury, fitness, availability or training updates from a head coach, team or reporter.",
        "patterns": (
            "{Player} and {Player2} remain ruled out for #{Team} against {Opponent}, confirms {HeadCoach}. The rest of the squad are fit and available.",
            "All of #{Team}'s injured players remain ruled out vs {Opponent}, confirms {HeadCoach}.",
            "{Player} is not taking part in #{Team} training today following a {injury}.",
            "BREAKING: {Player} is back in #{Team} training this afternoon following an injury. ✅",
            "BREAKING: {Player1}, {Player2}, and {Player3} are all absent from #{Team} training this afternoon.",
            "{Player} will miss {Opponent} vs #{Team} due to a {injury} and is ruled out until {return}, #{Team} have confirmed.",
            "{Player} will start for #{Team} vs {Opponent}, {HeadCoach} has confirmed.",
        ),
    },
    {
        "id": "reported_team_news",
        "when": "General team, ownership, schedule, kit, travel or business news without a formal announcement.",
        "patterns": (
            "#{Team} are expected to be active in the upcoming {window}, despite {context}.",
            "#{Team} are set to {action}.",
            "#{Team} will wear {kit} vs {Opponent} {when}.",
            "#{Team} will face {Opponent} in the {season} #{Competition} {stage}.",
            "#{Team} sponsor {Sponsor} has confirmed in a statement issued today that {fact}.",
            "#{Team} are top of the {League} table.",
            "#{Team} have confirmed that {fact}.",
        ),
    },
    {
        "id": "match_update",
        "when": "Result, schedule change or match-day update. Keep it to the scoreline/outcome and one decisive detail if the material gives it.",
        "patterns": (
            "#{Team} beat {Opponent} by {margin} in the {Competition} {stage}.",
            "#{Team} {score} {Opponent} in the {Competition} {stage}.",
            "{Player} scored {N} runs to help #{Team} beat {Opponent} by {margin}.",
            "#{Team} vs {Opponent} in the {Competition} {stage} has been {status}.",
            "#{Team} will play {Opponent} in the {Competition} {stage} on {date}.",
        ),
    },
    {
        "id": "stat_milestone",
        "when": "Numbers, records, streaks or milestones. Present perfect (has now / has become) and no invented stats or handles.",
        "patterns": (
            "{Player} has now scored {N} {Competition} runs for #{Team} at {Venue}.",
            "{Player} has become the {ordinal} #{Team} player to reach {N} {Competition} {metric}.",
            "{Player} completed the most {metric} ({N}), made the most {metric} ({N}), and won the most {metric} ({N}) in {Match}.",
            "#{Team} set a new {record} at {Venue} on {day} vs {Opponent}.",
            "{Player} ({N}) has now equalled the number of {award} won by {names}. 🏆",
            "{A} and {B} will face in the #{Competition} for a {ordinal} consecutive season; the most common fixture in the competition since {year} with {N} meetings.",
            "Today is the first time two #{Team} players [{A} and {B}] have {feat} since {names} in {Month}, {year}.",
        ),
    },
    {
        "id": "on_this_day",
        "when": "Anniversary or throwback posts. Use the #OnThisDay: prefix and keep the score/year/player details in square brackets where CT does.",
        "patterns": (
            "#OnThisDay: #{Team} {score} {Opponent} [{year}] — [{competition}] {Player} {performance}.",
            "#OnThisDay: #{Team} signed {Player} [{year}] — {N} appearances, {stat}.",
            "#OnThisDay: {Opponent} {score} #{Team} [{year}] — [{competition}] {Player} {performance}.",
        ),
    },
    {
        "id": "multi_item_list",
        "when": "Genuine 3+ item round-up such as a restructure, award list or squad list. Never for a normal one-fact update.",
        "patterns": (
            "OFFICIAL: #{Team} have confirmed {change}.",
            "▪️ {Role}: {Name}",
            "▪️ {Role}: {Name}",
            "{Award} {season}: {Month}: {Player}",
        ),
    },
)

STYLE_HOUSE_RULES = (
    "One standalone fact per post, usually 1-2 tight sentences. Many CT posts are a single 60-120 character sentence; never pad to hit a length.",
    "Start with the news: 'BREAKING:', 'OFFICIAL:', or the subject. No teaser, 'Report:', 'Rumour:', or leading emoji.",
    "'BREAKING:' only for a genuinely significant fresh development. 'OFFICIAL:' only when the supplied material confirms a team, league or governing body has announced, confirmed, signed, denied, named, voted, appointed or awarded it.",
    "Team hashtag goes inline as a natural noun where the team name would sit ('#SRH have ...', 'a new #SEC contract'). 0-1 team hashtag plus optionally one competition hashtag at the end (#IPL, #SA20, #TheHundred, #WPL). Total 0-2 hashtags; never a trailing stack.",
    "Emoji: usually none. At most 2, never at the start; flags for confirmed nationality, ✅/❌ for confirmed/denied, 🏆 for trophies or awards, 🧡 sparingly for SRH. No CTA emoji (👇 ⤵️) and no 🧵.",
    "Attribution: official team/league announcements carry no credit. Reported claims end with '[via @handle]' either at the end of the final sentence or as the final paragraph. Stat posts may end with a verified '@StatHandle' only when the material names it. Plain handles must be verified; never invent a handle or publisher.",
    "Quotes: use quotation marks only around words copied verbatim from the material. Indirect speech (no quote marks) is fine when the source only paraphrases. No exclamation marks outside quotes, no fan voice ('we/our/us'), no hype adjectives, no rhetorical questions.",
    "Use cricket vocabulary for SRH posts (Playing XI, innings, wickets, runs, head coach, captain) instead of football words (Starting XI, goals, manager). British English and wire-service neutrality; teams take plural verbs. No URLs, markdown, article-card CTAs, 'Read the full story', 'Thoughts?', thread numbering, or live minute-by-minute commentary.",
    "Never use Manchester City/football terms: #ManCity, #PL, #EPL, #UCL, #MCFC, #PremierLeague, Blues, Etihad, Pep, 🩵, or football-specific vocabulary. These patterns are shapes only: fill every slot only with facts present in the supplied material.",
    "The same shapes apply to all four Sunrisers teams (SRH, SEC, Leeds Men, Leeds Women); change only the team hashtag/name, competition and facts supplied by the material.",
)

HEADLINE_EXAMPLES = (
    "OFFICIAL: #SRH have confirmed the signing of {Player} on a {length} deal.",
    "BREAKING: #SRH are set to sign {Player} from {Team2}. An agreement on personal terms is in place for the {Role}.",
    "OFFICIAL: {Player} has been named #SRH Player of the Season. 🏆",
    "{Player} has now scored {N} runs for #SRH in the #IPL this season.",
    "{Player} has confirmed he will be available for the next match.",
    '{Player} on their return: "{quote}"',
    "#OnThisDay: #SRH beat {Opponent} by {margin} on this day in {year}.",
)


def render_style_patterns():
    """Renders the curated pattern library for the system prompt."""
    lines = []
    for group in STYLE_PATTERN_GROUPS:
        lines.append(f"[{group['id']}] {group['when']}")
        for pattern in group["patterns"]:
            lines.append(f"  - {pattern}")
        lines.append("")
    lines.append("[house_rules]")
    for rule in STYLE_HOUSE_RULES:
        lines.append(f"  - {rule}")
    return "\n".join(lines).strip()


def render_headline_examples():
    """Renders short SRH-shaped examples (placeholders stay literal)."""
    return "\n".join(f"  - {example}" for example in HEADLINE_EXAMPLES)
