"""Utilities for fetching Reddit thread JSON."""

from __future__ import annotations

from typing import Any
from urllib.parse import urlparse, urlunparse

import requests

DEFAULT_USER_AGENT = "redditree/0.1 (+https://github.com/eligooch/redditree)"
ALLOWED_HOST_KEYWORDS = ("reddit.com", "redd.it")


class RedditFetchError(RuntimeError):
    """Raised when a thread cannot be fetched."""


def build_json_url(url: str) -> str:
    """Return a Reddit JSON endpoint for the provided thread URL."""

    if not url:
        raise RedditFetchError("A Reddit thread URL is required")

    parsed = urlparse(url.strip())
    scheme = parsed.scheme or "https"
    if scheme not in {"http", "https"}:
        raise RedditFetchError("Only http and https URLs are supported")

    netloc = parsed.netloc or ""
    if not netloc and parsed.path:
        # Support URLs without scheme like reddit.com/foo
        netloc, path = (parsed.path.split("/", 1) + [""])[:2]
        parsed = parsed._replace(netloc=netloc, path=f"/{path}")
        netloc = parsed.netloc

    if not netloc:
        raise RedditFetchError("Invalid Reddit URL: missing host")

    if not any(keyword in netloc for keyword in ALLOWED_HOST_KEYWORDS):
        raise RedditFetchError("The provided URL does not appear to be a Reddit thread")

    path = parsed.path or ""
    if not path or path == "/":
        raise RedditFetchError("The URL must point to a specific thread")

    if path.endswith(".json"):
        json_path = path
    else:
        if not path.endswith("/"):
            path = f"{path}/"
        json_path = f"{path}.json"

    cleaned = parsed._replace(path=json_path, params="", query="", fragment="")
    return urlunparse(cleaned)


def fetch_thread(url: str, *, user_agent: str | None = None, timeout: float = 10.0) -> list[Any]:
    """Fetch and return the Reddit thread payload."""

    json_url = build_json_url(url)
    headers = {"User-Agent": user_agent or DEFAULT_USER_AGENT}

    try:
        response = requests.get(json_url, headers=headers, timeout=timeout)
        response.raise_for_status()
    except requests.RequestException as exc:  # pragma: no cover - network failure path
        raise RedditFetchError(str(exc)) from exc

    try:
        payload = response.json()
    except ValueError as exc:  # pragma: no cover - malformed payload
        raise RedditFetchError("The server returned invalid JSON") from exc

    if not isinstance(payload, list):
        raise RedditFetchError("Unexpected response from Reddit API")

    return payload
