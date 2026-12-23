"""URL validation & SSRF protection helpers for external feeds and source links."""

import html
import ipaddress
import re
from urllib.parse import urlparse


_TAG_RE = re.compile(r"<[^>]+>")
_WS_RE = re.compile(r"\s+")


def validate_external_http_url(url: str) -> str:
    cleaned = (url or "").strip()
    if not cleaned:
        raise ValueError("URL cannot be empty.")
    parsed = urlparse(cleaned)
    if parsed.scheme.lower() not in ("http", "https") or not parsed.netloc:
        raise ValueError("URL must be a valid http:// or https:// address.")
    hostname = (parsed.hostname or "").lower()
    if hostname in ("localhost", "localhost.localdomain") or hostname.endswith(".local"):
        raise ValueError("Localhost/internal network URLs are not permitted.")
    try:
        ip_obj = ipaddress.ip_address(hostname)
        if (
            ip_obj.is_private
            or ip_obj.is_loopback
            or ip_obj.is_link_local
            or ip_obj.is_multicast
            or ip_obj.is_reserved
        ):
            raise ValueError("Private or reserved IP addresses are not permitted.")
    except ValueError as exc:
        if "not permitted" in str(exc):
            raise
    return cleaned


def clean_html_text(raw: str) -> str:
    """Strip HTML tags and decode HTML entities safely."""
    if not raw:
        return ""
    unescaped = html.unescape(raw)
    stripped = _TAG_RE.sub(" ", unescaped)
    return _WS_RE.sub(" ", stripped).strip()
