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
import re
import socket
from urllib.parse import urljoin, urlsplit

import bs4
import requests

ARTICLE_MAX_BYTES = 2_000_000
ARTICLE_MAX_CHARS = 12_000
ARTICLE_MIN_CHARS = 180
ARTICLE_TIMEOUT = (5, 10)
ARTICLE_MAX_REDIRECTS = 5
ARTICLE_MAX_PARAGRAPHS = 120

USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
)

_ALLOWED_PORTS = (80, 443)
_ALLOWED_CONTENT_TYPES = ("text/html", "application/xhtml+xml")
_STANDARD_PORTS = {"http": 80, "https": 443}
_BOILERPLATE_TAGS = (
    "script", "style", "noscript", "nav", "header", "footer", "aside",
    "form", "iframe", "svg", "canvas", "template", "button", "select",
    "input", "figure", "figcaption",
)
_CONTENT_SELECTORS = (
    '[itemprop="articleBody"]',
    "article",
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
    "main",
)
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


def _best_content_container(soup):
    best = None
    best_score = 0
    for selector in _CONTENT_SELECTORS:
        try:
            candidates = soup.select(selector)
        except Exception:
            candidates = []
        for candidate in candidates:
            score = sum(len(_clean_space(p.get_text(" ", strip=True))) for p in candidate.find_all("p"))
            if score > best_score:
                best = candidate
                best_score = score
        if best is not None and best_score >= 120:
            break
    if best is not None and best_score >= 120:
        return best
    return soup.body or soup


def extract_article_from_html(html_data, url):
    """Extracts title, body text and useful metadata from fetched HTML."""
    soup = bs4.BeautifulSoup(html_data, "html.parser")

    title = _meta_content(soup, property="og:title") or _meta_content(soup, name="twitter:title")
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
    )
    if not byline:
        author_tag = soup.select_one("[rel='author'], .byline, .author, .article-author")
        if author_tag:
            byline = _clean_space(author_tag.get_text(" ", strip=True))
    byline = byline[:160]

    site_name = (
        _meta_content(soup, property="og:site_name")
        or _meta_content(soup, name="application-name")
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
    )

    for tag in soup.find_all(_BOILERPLATE_TAGS):
        tag.decompose()

    container = _best_content_container(soup)
    blocks = []
    seen = set()
    for element in container.find_all(["p", "h2", "h3", "li"]):
        if element.name == "li" and element.find("p"):
            continue
        text = _clean_space(element.get_text(" ", strip=True))
        if len(text) < 20 or text in seen:
            continue
        seen.add(text)
        blocks.append(text)
        if len(blocks) >= ARTICLE_MAX_PARAGRAPHS:
            break

    body_text = "\n\n".join(blocks)
    for handle in _collect_handles(body_text):
        handles.add(handle)

    page_text = _clean_space(soup.get_text(" ", strip=True)).lower()
    paywalled = any(marker in page_text for marker in _PAYWALL_MARKERS)

    return {
        "title": title[:300],
        "text": _clip_text(body_text),
        "byline": byline,
        "site_name": site_name[:160],
        "canonical_url": canonical_url,
        "published_at": published_at,
        "handles": sorted(handles),
        "paywalled": paywalled,
        "truncated": len(body_text) > len(_clip_text(body_text)),
    }


def _is_google_news_host(url):
    host = (urlsplit(str(url or "")).hostname or "").lower()
    return host == "news.google.com" or host.endswith(".news.google.com")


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
        host = (urlsplit(candidate).hostname or "").lower()
        if host == "google.com" or host.endswith(".google.com"):
            continue
        if validate_public_url(candidate)[0]:
            return candidate
    return ""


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
        if target and target != fetch_url:
            data, final_url, truncated = _fetch_html_safely(target)
    return data, final_url, truncated


def _fallback_article(story, note, resolved_url=""):
    return {
        "extraction_status": "rss_fallback",
        "url": str(story.get("link") or ""),
        "resolved_url": resolved_url,
        "title": str(story.get("title") or ""),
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
    if len(body) < ARTICLE_MIN_CHARS:
        note = "paywall" if extracted.get("paywalled") else "insufficient_article_text"
        return _fallback_article(
            story,
            note,
            resolved_url=extracted.get("canonical_url") or final_url,
        )
    return {
        "extraction_status": "full_article",
        "url": link,
        "resolved_url": extracted.get("canonical_url") or final_url,
        "title": extracted.get("title") or str(story.get("title") or ""),
        "text": body,
        "byline": extracted.get("byline") or "",
        "site_name": extracted.get("site_name") or str(story.get("source") or ""),
        "handles": list(extracted.get("handles") or []),
        "note": "truncated" if (truncated or extracted.get("truncated")) else "",
    }
