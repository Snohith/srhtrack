"""Safely fetch a public story page and pull out its main article text.

Security posture for links that come from RSS feeds:
  - only http/https on standard web ports, no URL credentials;
  - DNS results must all be public (private, loopback, link-local, reserved,
    multicast and unspecified addresses are rejected);
  - every redirect hop is re-validated before it is fetched;
  - no cookies, no proxies from the environment, bounded timeouts, redirect
    count and response size;
  - the fetched HTML is treated as untrusted data: scripts/styles/navigation
    are stripped and only plain text/metadata leave this module.

Any failure degrades cleanly to the RSS title + summary (rss_fallback) so
the drafting stage can still work without the full page.
"""
from __future__ import annotations

import base64
import ipaddress
import json
import re
import socket
from urllib.parse import urljoin, urlsplit

import bs4
import requests

ARTICLE_MAX_BYTES = 2_000_000
ARTICLE_MAX_CHARS = 20_000
ARTICLE_MIN_CHARS = 180
ARTICLE_TIMEOUT = (5, 10)
ARTICLE_MAX_REDIRECTS = 5
ARTICLE_MAX_PARAGRAPHS = 300
GOOGLE_NEWS_BATCH_MAX_BYTES = 64_000

USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
)

_ALLOWED_PORTS = (80, 443)
_ALLOWED_CONTENT_TYPES = ("text/html", "application/xhtml+xml")
_STANDARD_PORTS = {"http": 80, "https": 443}
_GOOGLE_NEWS_BATCH_URL = "https://news.google.com/_/DotsSplashUi/data/batchexecute"
_GOOGLE_NEWS_HOST_RE = re.compile(
    r"news\.google\.(?:com|[a-z]{2,3}|co\.[a-z]{2,3}|com\.[a-z]{2,3})"
)
_GOOGLE_HOST_RE = re.compile(
    r"(?:^|\.)google\.(?:com|[a-z]{2,3}|co\.[a-z]{2,3}|com\.[a-z]{2,3})$"
)
_GOOGLE_NEWS_ID_RE = re.compile(r"[A-Za-z0-9_-]{10,}")
_GOOGLE_NEWS_TS_RE = re.compile(r"\d{9,14}")
_GOOGLE_NEWS_SIG_RE = re.compile(r"[^\"'<>\s]{8,4096}")
_BOILERPLATE_TAGS = (
    "script", "style", "noscript", "nav", "header", "footer", "aside",
    "form", "iframe", "svg", "canvas", "template", "button", "select",
    "input", "figure", "figcaption",
)
_NOISE_SELECTORS = (
    ".related", ".related-articles", ".related-stories", ".recommended",
    ".read-more", ".read-next", ".share", ".social", ".social-share",
    ".comments", "#comments", ".newsletter", ".subscribe", ".advert",
    ".advertisement", ".promo", ".breadcrumb", ".breadcrumbs", ".tags",
    ".author-bio", ".more-stories", ".trending", ".outbrain",
)
_CONTENT_SELECTORS = (
    '[itemprop="articleBody"]',
    ".article-body",
    ".article__body",
    ".articleBody",
    ".story-body",
    ".story__body",
    ".entry-content",
    ".post-content",
    ".article-content",
    ".article__content",
    ".story-content",
    ".content-body",
    ".rich-text",
    ".prose",
    "#article-body",
    "#articleBody",
    "article",
    "main",
)
_BLOCK_TAGS = ("p", "h2", "h3", "h4", "li", "blockquote")
_JSONLD_ARTICLE_TYPES = frozenset({
    "newsarticle", "article", "blogposting", "reportagenewsarticle",
    "sportsarticle", "liveblogposting",
})
_PAYWALL_MARKERS = (
    "subscribe to continue reading",
    "already a subscriber",
    "sign in to continue",
    "create a free account to continue",
    "this article is for subscribers",
)
_HANDLE_RE = re.compile(r"(?<![\w.])@([A-Za-z0-9_]{1,15})\b")
_EMBEDDED_HANDLE_RE = re.compile(
    r"(?:x\.com|twitter\.com)/([A-Za-z0-9_]{1,15})(?:[/?#]|$)",
    re.IGNORECASE,
)


class ArticleFetchError(Exception):
    """A specific, safe-to-log reason why the public page could not be read."""


def _is_public_ip(ip):
    if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped is not None:
        ip = ip.ipv4_mapped
    return bool(
        ip.is_global
        and not (
            ip.is_private
            or ip.is_loopback
            or ip.is_link_local
            or ip.is_multicast
            or ip.is_reserved
            or ip.is_unspecified
        )
    )


def resolve_host_ips(hostname, port):
    """Resolves a hostname to IP objects (kept separate so tests can fake DNS)."""
    infos = socket.getaddrinfo(hostname, port, type=socket.SOCK_STREAM)
    ips = []
    for info in infos:
        raw = str(info[4][0]).split("%", 1)[0]
        ips.append(ipaddress.ip_address(raw))
    if not ips:
        raise socket.gaierror("no addresses")
    return ips


def validate_public_url(url):
    """Returns (ok, reason) for a URL the reader may fetch."""
    try:
        raw = str(url or "").strip()
        parsed = urlsplit(raw)
        scheme = parsed.scheme.lower()
        if scheme not in ("http", "https"):
            return False, "scheme"
        if parsed.username or parsed.password:
            return False, "credentials"
        host = (parsed.hostname or "").strip(".").lower()
        if not host:
            return False, "missing_host"
        port = parsed.port or _STANDARD_PORTS[scheme]
        if port not in _ALLOWED_PORTS:
            return False, "port"
        try:
            literal_ip = ipaddress.ip_address(host)
        except ValueError:
            literal_ip = None
        if literal_ip is not None:
            return (True, "") if _is_public_ip(literal_ip) else (False, "private_ip")
        try:
            ips = resolve_host_ips(host, port)
        except Exception:
            return False, "unresolvable"
        if not ips or any(not _is_public_ip(ip) for ip in ips):
            return False, "private_ip"
        return True, ""
    except Exception:
        return False, "invalid_url"


def _clip_text(text, limit=ARTICLE_MAX_CHARS):
    text = str(text or "")
    if len(text) <= limit:
        return text
    clipped = text[:limit]
    cut = max(clipped.rfind("\n"), clipped.rfind(". "))
    if cut > limit * 0.6:
        clipped = clipped[: cut + 1]
    return clipped.rstrip()


def _new_public_session():
    """A fresh requests session that ignores proxy/netrc environment config."""
    session = requests.Session()
    session.trust_env = False
    return session


def _fetch_html_safely(
    url,
    max_bytes=ARTICLE_MAX_BYTES,
    timeout=ARTICLE_TIMEOUT,
    max_redirects=ARTICLE_MAX_REDIRECTS,
):
    """Fetches public HTML, validating every redirect hop. Returns (bytes, final_url, truncated)."""
    current = str(url or "").strip()
    for _ in range(max_redirects + 1):
        ok, reason = validate_public_url(current)
        if not ok:
            raise ArticleFetchError(reason)
        with _new_public_session() as session:
            try:
                response = session.get(
                    current,
                    headers={
                        "User-Agent": USER_AGENT,
                        "Accept": "text/html,application/xhtml+xml;q=0.9,*/*;q=0.5",
                    },
                    timeout=timeout,
                    stream=True,
                    allow_redirects=False,
                )
            except Exception as exc:
                raise ArticleFetchError(f"request_{type(exc).__name__}") from exc
            try:
                status = int(getattr(response, "status_code", 0) or 0)
                headers = getattr(response, "headers", {}) or {}
                location = headers.get("Location") or headers.get("location")
                if status in (301, 302, 303, 307, 308) and location:
                    current = urljoin(current, str(location).strip())
                    continue
                if status != 200:
                    raise ArticleFetchError(f"http_{status}")
                content_type = str(headers.get("Content-Type") or headers.get("content-type") or "")
                media_type = content_type.split(";", 1)[0].strip().lower()
                if media_type and media_type not in _ALLOWED_CONTENT_TYPES:
                    raise ArticleFetchError("not_html")
                chunks = []
                total = 0
                truncated = False
                for chunk in response.iter_content(8192):
                    if not chunk:
                        continue
                    chunks.append(chunk)
                    total += len(chunk)
                    if total >= max_bytes:
                        truncated = True
                        break
                data = b"".join(chunks)[:max_bytes]
                return data, current, truncated
            finally:
                close = getattr(response, "close", None)
                if callable(close):
                    close()
    raise ArticleFetchError("too_many_redirects")


def _clean_space(text):
    return " ".join(str(text or "").split()).strip()


def _meta_content(soup, **attrs):
    tag = soup.find("meta", attrs=attrs)
    if not tag:
        return ""
    value = tag.get("content")
    return _clean_space(value) if value else ""


def _collect_handles(value):
    handles = set()
    text = str(value or "")
    for match in _HANDLE_RE.finditer(text):
        handles.add(match.group(1))
    for match in _EMBEDDED_HANDLE_RE.finditer(text):
        handles.add(match.group(1))
    stripped = text.strip().lstrip("@")
    if re.fullmatch(r"[A-Za-z0-9_]{1,15}", stripped or ""):
        handles.add(stripped)
    return handles


def _iter_jsonld_nodes(value):
    if isinstance(value, list):
        for item in value:
            for node in _iter_jsonld_nodes(item):
                yield node
    elif isinstance(value, dict):
        yield value
        graph = value.get("@graph")
        if graph is not None:
            for node in _iter_jsonld_nodes(graph):
                yield node


def _jsonld_text(value):
    if isinstance(value, str):
        return _clean_space(value)
    if isinstance(value, list):
        parts = [_jsonld_text(item) for item in value]
        return ", ".join(part for part in parts if part)
    if isinstance(value, dict):
        for key in ("name", "headline", "description"):
            text = _jsonld_text(value.get(key))
            if text:
                return text
    return ""


def _jsonld_body_text(node):
    raw = node.get("articleBody")
    if isinstance(raw, list):
        raw = " ".join(str(item) for item in raw if isinstance(item, str))
    if not isinstance(raw, str):
        return ""
    text = raw.replace("\r\n", "\n").replace("\r", "\n").strip()
    if not text:
        return ""
    if "<" in text and ">" in text:
        try:
            text = bs4.BeautifulSoup(text, "html.parser").get_text("\n\n", strip=True)
        except Exception:
            pass
    lines = [_clean_space(line) for line in text.splitlines()]
    return "\n\n".join(line for line in lines if line)


def _extract_jsonld_info(soup):
    nodes = []
    for script in soup.find_all(
        "script", attrs={"type": re.compile(r"application/ld\+json", re.IGNORECASE)}
    ):
        raw = script.string or script.get_text() or ""
        raw = raw.strip()
        if raw.startswith("<!--"):
            raw = raw[4:]
        if raw.endswith("-->"):
            raw = raw[:-3]
        raw = raw.strip()
        if not raw:
            continue
        try:
            parsed = json.loads(raw)
        except Exception:
            continue
        for node in _iter_jsonld_nodes(parsed):
            if isinstance(node, dict):
                nodes.append(node)

    article_nodes = []
    for node in nodes:
        raw_type = node.get("@type")
        types = {
            str(t).strip().lower()
            for t in (raw_type if isinstance(raw_type, list) else [raw_type])
            if t
        }
        if types & _JSONLD_ARTICLE_TYPES:
            article_nodes.append(node)
    preferred = article_nodes + [node for node in nodes if node not in article_nodes]

    def first_field(*keys):
        for node in preferred:
            for key in keys:
                text = _jsonld_text(node.get(key))
                if text:
                    return text
        return ""

    title = first_field("headline")
    if not title:
        for node in article_nodes:
            text = _jsonld_text(node.get("name"))
            if text:
                title = text
                break

    body = ""
    for node in preferred:
        candidate = _jsonld_body_text(node)
        if len(candidate) > len(body):
            body = candidate
    published = first_field("datePublished", "dateCreated")
    return {
        "title": title,
        "description": first_field("description"),
        "body": body,
        "byline": first_field("author"),
        "site_name": first_field("publisher"),
        "published_at": published,
    }


def _container_score(candidate):
    score = 0
    for element in candidate.find_all(_BLOCK_TAGS):
        if element.name == "li" and element.find("p"):
            continue
        text = _clean_space(element.get_text(" ", strip=True))
        if len(text) >= 20:
            score += len(text)
    for div in candidate.find_all("div"):
        if div.find([*_BLOCK_TAGS, "div"]):
            continue
        text = _clean_space(div.get_text(" ", strip=True))
        if len(text) >= 50:
            score += len(text)
    return score


def _best_content_container(soup):
    best = None
    best_score = 0
    for selector in _CONTENT_SELECTORS:
        try:
            candidates = soup.select(selector)
        except Exception:
            candidates = []
        for candidate in candidates:
            score = _container_score(candidate)
            if score > best_score:
                best = candidate
                best_score = score
    if best is not None and best_score >= 120:
        return best
    return soup.body or soup


def _extract_blocks(container):
    blocks = []
    seen = set()
    for element in container.find_all([*_BLOCK_TAGS, "div"]):
        if element.name == "li" and element.find("p"):
            continue
        if element.name == "blockquote" and element.find("p"):
            continue
        if element.name == "div":
            if element.find([*_BLOCK_TAGS, "div"]):
                continue
            text = _clean_space(element.get_text(" ", strip=True))
            if len(text) < 50:
                continue
        else:
            text = _clean_space(element.get_text(" ", strip=True))
            minimum = 4 if element.name in ("h2", "h3", "h4") else 20
            if len(text) < minimum:
                continue
        if text in seen:
            continue
        seen.add(text)
        blocks.append(text)
        if len(blocks) >= ARTICLE_MAX_PARAGRAPHS:
            break
    return blocks


def extract_article_from_html(html_data, url):
    """Extracts title, body text and useful metadata from fetched HTML."""
    soup = bs4.BeautifulSoup(html_data, "html.parser")
    jsonld = _extract_jsonld_info(soup)

    title = (
        _meta_content(soup, property="og:title")
        or _meta_content(soup, name="twitter:title")
        or jsonld["title"]
    )
    if not title:
        h1 = soup.find("h1")
        if h1:
            title = _clean_space(h1.get_text(" ", strip=True))
    if not title and soup.title:
        title = _clean_space(soup.title.get_text(" ", strip=True))

    handles = set()
    for attrs in (
        {"name": "twitter:site"},
        {"name": "twitter:creator"},
        {"property": "twitter:site"},
        {"property": "twitter:creator"},
    ):
        value = _meta_content(soup, **attrs)
        if value:
            handles.update(_collect_handles(value))
    for attrs in (
        {"name": "author"},
        {"property": "article:author"},
        {"name": "parsely-author"},
    ):
        value = _meta_content(soup, **attrs)
        if value:
            handles.update(_collect_handles(value))

    byline = (
        _meta_content(soup, name="author")
        or _meta_content(soup, property="article:author")
        or _meta_content(soup, name="parsely-author")
        or jsonld["byline"]
    )
    if not byline:
        author_tag = soup.select_one("[rel='author'], .byline, .author, .article-author")
        if author_tag:
            byline = _clean_space(author_tag.get_text(" ", strip=True))
    byline = byline[:160]

    description = (
        _meta_content(soup, property="og:description")
        or _meta_content(soup, name="description")
        or _meta_content(soup, name="twitter:description")
        or jsonld["description"]
    )[:1000]

    site_name = (
        _meta_content(soup, property="og:site_name")
        or _meta_content(soup, name="application-name")
        or jsonld["site_name"]
    )
    canonical_url = ""
    canonical = soup.find("link", rel=lambda v: v and "canonical" in str(v).lower())
    if canonical and canonical.get("href"):
        canonical_url = urljoin(url, str(canonical.get("href")).strip())
    if not canonical_url:
        og_url = _meta_content(soup, property="og:url")
        if og_url:
            canonical_url = urljoin(url, og_url)
    published_at = (
        _meta_content(soup, property="article:published_time")
        or _meta_content(soup, name="pubdate")
        or _meta_content(soup, name="date")
        or jsonld["published_at"]
    )

    for value in (title, description, byline):
        handles.update(_collect_handles(value))

    for tag in soup.find_all(_BOILERPLATE_TAGS):
        if tag.parent is not None:
            tag.decompose()

    # Check paywall markers before noise removal so subscribe prompts are not stripped first.
    page_text = _clean_space(soup.get_text(" ", strip=True)).lower()
    paywalled = any(marker in page_text for marker in _PAYWALL_MARKERS)

    for selector in _NOISE_SELECTORS:
        try:
            noise_tags = soup.select(selector)
        except Exception:
            noise_tags = []
        for tag in noise_tags:
            if getattr(tag, "decomposed", False) or tag.parent is None:
                continue
            tag.decompose()

    container = _best_content_container(soup)
    blocks = _extract_blocks(container)
    body_text = "\n\n".join(blocks)

    jsonld_body = jsonld["body"]
    if jsonld_body and len(jsonld_body) >= ARTICLE_MIN_CHARS:
        if len(body_text) < ARTICLE_MIN_CHARS or len(jsonld_body) > len(body_text) * 1.25:
            body_text = jsonld_body

    for handle in _collect_handles(body_text):
        handles.add(handle)

    clipped = _clip_text(body_text)
    return {
        "title": title[:300],
        "description": description,
        "text": clipped,
        "byline": byline,
        "site_name": site_name[:160],
        "canonical_url": canonical_url,
        "published_at": published_at,
        "handles": sorted(handles),
        "paywalled": paywalled,
        "truncated": len(body_text) > len(clipped),
    }


def _is_google_news_host(url):
    host = (urlsplit(str(url or "")).hostname or "").lower().rstrip(".")
    return bool(_GOOGLE_NEWS_HOST_RE.fullmatch(host))


def _is_google_host(host):
    host = str(host or "").lower().rstrip(".")
    return bool(_GOOGLE_HOST_RE.search(host))


def _decode_google_news_link(url):
    """Old-style Google News RSS links carry the publisher URL in base64."""
    if not _is_google_news_host(url):
        return ""
    try:
        parts = [p for p in urlsplit(url).path.split("/") if p]
        if "articles" not in parts:
            return ""
        token = parts[parts.index("articles") + 1]
        token = token.split("?", 1)[0]
        padded = token + "=" * (-len(token) % 4)
        raw = base64.urlsafe_b64decode(padded.encode("ascii"))
        match = re.search(rb"https?://[\x21-\x7e]+", raw)
        if not match:
            return ""
        candidate = match.group(0).decode("ascii", "ignore")
        if _is_google_host(urlsplit(candidate).hostname):
            return ""
        return candidate if validate_public_url(candidate)[0] else ""
    except Exception:
        return ""


def _find_redirect_target_in_html(html_data, base_url):
    """Finds the publisher URL hidden in a Google News / redirect interstitial page."""
    try:
        soup = bs4.BeautifulSoup(html_data, "html.parser")
    except Exception:
        return ""
    candidates = []
    for anchor in soup.find_all("a", href=True):
        href = str(anchor.get("href") or "").strip()
        if href.startswith(("http://", "https://")):
            candidates.append(href)
    for meta in soup.find_all("meta"):
        if str(meta.get("http-equiv") or "").lower() == "refresh":
            content = str(meta.get("content") or "")
            match = re.search(r"url\s*=\s*['\"]?([^'\";]+)", content, re.IGNORECASE)
            if match:
                candidates.append(urljoin(base_url, match.group(1).strip()))
    text = html_data.decode("utf-8", "ignore") if isinstance(html_data, (bytes, bytearray)) else str(html_data or "")
    for pattern in (
        r"""data-n-au=["'](https?://[^"']+)["']""",
        r"""(?:window\.location(?:\.href)?\s*=\s*|location\.replace\(\s*)["'](https?://[^"']+)["']""",
    ):
        candidates.extend(m.group(1) for m in re.finditer(pattern, text, re.IGNORECASE))
    for candidate in candidates:
        if _is_google_host(urlsplit(candidate).hostname):
            continue
        if validate_public_url(candidate)[0]:
            return candidate
    return ""


def _google_news_article_signature(html_data):
    """Returns (sg, ts) hidden in a modern Google News article shell page."""
    try:
        soup = bs4.BeautifulSoup(html_data, "html.parser")
    except Exception:
        return "", ""
    sg_node = soup.find(attrs={"data-n-a-sg": True})
    ts_node = soup.find(attrs={"data-n-a-ts": True}) or sg_node
    if not sg_node or not ts_node:
        return "", ""
    sg = str(sg_node.get("data-n-a-sg") or "").strip()
    ts = str(ts_node.get("data-n-a-ts") or "").strip()
    if not _GOOGLE_NEWS_SIG_RE.fullmatch(sg) or not _GOOGLE_NEWS_TS_RE.fullmatch(ts):
        return "", ""
    return sg, ts


def _google_news_batch_payload(article_id, ts, sg):
    request = [
        "garturlreq",
        [
            ["X", "X", ["X", "X"], None, None, 1, 1, "US:en", None, 1,
             None, None, None, None, None, 0, 1],
            "X", "X", 1, [1, 1, 1], 1, 1, None, 0, 0, None, 0,
        ],
        article_id,
        int(ts),
        sg,
    ]
    inner = json.dumps(request, separators=(",", ":"))
    return json.dumps([[["Fbv4je", inner]]], separators=(",", ":"))


def _post_google_news_batch(payload):
    with _new_public_session() as session:
        try:
            response = session.post(
                _GOOGLE_NEWS_BATCH_URL,
                headers={
                    "User-Agent": USER_AGENT,
                    "Content-Type": "application/x-www-form-urlencoded;charset=UTF-8",
                },
                data={"f.req": payload},
                timeout=ARTICLE_TIMEOUT,
                stream=True,
                allow_redirects=False,
            )
        except Exception as exc:
            raise ArticleFetchError(f"google_news_{type(exc).__name__}") from exc
        try:
            status = int(getattr(response, "status_code", 0) or 0)
            if status != 200:
                raise ArticleFetchError(f"google_news_http_{status}")
            chunks = []
            total = 0
            for chunk in response.iter_content(4096):
                if not chunk:
                    continue
                chunks.append(chunk)
                total += len(chunk)
                if total >= GOOGLE_NEWS_BATCH_MAX_BYTES:
                    break
            return b"".join(chunks)[:GOOGLE_NEWS_BATCH_MAX_BYTES]
        finally:
            close = getattr(response, "close", None)
            if callable(close):
                close()


def _find_garturlres(value):
    if isinstance(value, str):
        candidate = value.strip()
        if candidate.startswith("[") and "garturlres" in candidate:
            try:
                parsed = json.loads(candidate)
            except Exception:
                return ""
            if isinstance(parsed, list) and parsed and parsed[0] == "garturlres":
                for item in parsed[1:]:
                    if isinstance(item, str) and item.startswith(("http://", "https://")):
                        return item
        return ""
    if isinstance(value, list):
        for item in value:
            found = _find_garturlres(item)
            if found:
                return found
    elif isinstance(value, dict):
        for item in value.values():
            found = _find_garturlres(item)
            if found:
                return found
    return ""


def _parse_google_news_batch_response(raw):
    text = raw.decode("utf-8", "ignore") if isinstance(raw, (bytes, bytearray)) else str(raw or "")
    cleaned = re.sub(r"^\)\]\}'\s*", "", text).strip()
    candidates = [cleaned]
    candidates.extend(segment.strip() for segment in cleaned.splitlines() if segment.strip())
    seen = set()
    for segment in candidates:
        if segment in seen or "garturlres" not in segment:
            continue
        seen.add(segment)
        try:
            parsed = json.loads(segment)
        except Exception:
            continue
        candidate = _find_garturlres(parsed)
        if not candidate:
            continue
        if _is_google_host(urlsplit(candidate).hostname):
            continue
        if validate_public_url(candidate)[0]:
            return candidate
    return ""


def _resolve_google_news_modern(html_data, base_url):
    """Resolves a modern Google News shell link through Google's own batch endpoint."""
    if not _is_google_news_host(base_url):
        return ""
    try:
        parts = [p for p in urlsplit(str(base_url)).path.split("/") if p]
        if "articles" not in parts:
            return ""
        article_id = parts[parts.index("articles") + 1].split("?", 1)[0]
        if not _GOOGLE_NEWS_ID_RE.fullmatch(article_id or ""):
            return ""
    except Exception:
        return ""
    sg, ts = _google_news_article_signature(html_data)
    if not sg or not ts:
        return ""
    payload = _google_news_batch_payload(article_id, ts, sg)
    response = _post_google_news_batch(payload)
    return _parse_google_news_batch_response(response)


def _fetch_story_page(link):
    """Fetches the story URL, resolving Google News redirect links when possible.

    Returns (html_bytes, final_url, truncated). Raises ArticleFetchError.
    """
    fetch_url = link
    if _is_google_news_host(link):
        decoded = _decode_google_news_link(link)
        if decoded:
            fetch_url = decoded
    data, final_url, truncated = _fetch_html_safely(fetch_url)
    if _is_google_news_host(final_url):
        target = _find_redirect_target_in_html(data, final_url)
        if not target:
            target = _resolve_google_news_modern(data, final_url)
        if target and target != fetch_url:
            data, final_url, truncated = _fetch_html_safely(target)
    if _is_google_news_host(final_url):
        raise ArticleFetchError("google_news_unresolved")
    return data, final_url, truncated


def _fallback_article(story, note, resolved_url=""):
    return {
        "extraction_status": "rss_fallback",
        "url": str(story.get("link") or ""),
        "resolved_url": resolved_url,
        "title": str(story.get("title") or ""),
        "description": "",
        "text": str(story.get("summary") or ""),
        "byline": "",
        "site_name": str(story.get("source") or ""),
        "handles": [],
        "note": note,
    }


def read_article_for_story(story):
    """Fetches and extracts the full story; falls back to RSS title+summary.

    Never raises: every failure returns an rss_fallback dict with a short
    reason in `note`.
    """
    story = dict(story or {})
    link = str(story.get("link") or "").strip()
    if not link:
        return _fallback_article(story, "missing_link")
    ok, reason = validate_public_url(link)
    if not ok:
        return _fallback_article(story, f"unsafe_url_{reason}")
    try:
        data, final_url, truncated = _fetch_story_page(link)
        extracted = extract_article_from_html(data, final_url)
    except ArticleFetchError as exc:
        return _fallback_article(story, f"fetch_{exc}")
    except Exception as exc:
        return _fallback_article(story, f"extract_{type(exc).__name__}")

    body = extracted.get("text") or ""
    if extracted.get("paywalled"):
        return _fallback_article(
            story,
            "paywall",
            resolved_url=extracted.get("canonical_url") or final_url,
        )
    if len(body) < ARTICLE_MIN_CHARS:
        return _fallback_article(
            story,
            "insufficient_article_text",
            resolved_url=extracted.get("canonical_url") or final_url,
        )
    return {
        "extraction_status": "full_article",
        "url": link,
        "resolved_url": extracted.get("canonical_url") or final_url,
        "title": extracted.get("title") or str(story.get("title") or ""),
        "description": extracted.get("description") or "",
        "text": body,
        "byline": extracted.get("byline") or "",
        "site_name": extracted.get("site_name") or str(story.get("source") or ""),
        "handles": list(extracted.get("handles") or []),
        "note": "truncated" if (truncated or extracted.get("truncated")) else "",
    }
