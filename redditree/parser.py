"""Convert Reddit JSON payloads into tree-friendly data structures."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Iterable, List, Optional


class RedditParseError(RuntimeError):
    """Raised when Reddit data cannot be transformed into a tree."""


@dataclass
class CommentNode:
    body: str
    author: Optional[str]
    score: Optional[int]
    children: List["CommentNode"] = field(default_factory=list)
    is_more: bool = False
    more_count: int = 0


@dataclass
class ThreadTree:
    title: str
    author: Optional[str]
    score: Optional[int]
    subreddit: Optional[str]
    comments: List[CommentNode]


class _LimitTracker:
    def __init__(self, limit: Optional[int]) -> None:
        if limit is None:
            self.limit = None
        else:
            self.limit = max(0, limit)
        self.count = 0

    def can_add(self) -> bool:
        if self.limit is None:
            return True
        return self.count < self.limit

    def record(self) -> None:
        self.count += 1


def parse_thread(payload: Any, *, depth_limit: Optional[int] = 5, total_limit: Optional[int] = 50) -> ThreadTree:
    """Parse a fetched payload into a ThreadTree."""

    if not isinstance(payload, list) or len(payload) < 2:
        raise RedditParseError("Unexpected data format returned by Reddit")

    submission_listing = payload[0]
    comments_listing = payload[1]

    try:
        submission = submission_listing["data"]["children"][0]["data"]
    except (KeyError, IndexError, TypeError) as exc:
        raise RedditParseError("Unable to find thread metadata in payload") from exc

    title = submission.get("title") or "Untitled thread"
    author = submission.get("author")
    score = submission.get("score")
    subreddit = submission.get("subreddit")

    try:
        children = comments_listing["data"]["children"]
    except (KeyError, TypeError) as exc:
        raise RedditParseError("Unable to find thread comments in payload") from exc

    tracker = _LimitTracker(total_limit)
    max_depth = None if depth_limit is None else max(0, depth_limit)

    comment_nodes: List[CommentNode] = []
    if max_depth != 0:
        for child in _ensure_iterable(children):
            node = _parse_comment(child, current_depth=1, max_depth=max_depth, tracker=tracker)
            if node is not None:
                comment_nodes.append(node)

    return ThreadTree(
        title=title,
        author=author,
        score=score,
        subreddit=subreddit,
        comments=comment_nodes,
    )


def _ensure_iterable(children: Any) -> Iterable[Any]:
    if isinstance(children, list):
        return children
    return []


def _parse_comment(
    obj: Any,
    *,
    current_depth: int,
    max_depth: Optional[int],
    tracker: _LimitTracker,
) -> Optional[CommentNode]:
    if not isinstance(obj, dict):
        return None

    kind = obj.get("kind")
    data = obj.get("data") or {}

    if kind == "more":
        count = data.get("count") or len(data.get("children") or [])
        label = f"[{count} more replies]" if count else "[more replies]"
        return CommentNode(body=label, author=None, score=None, is_more=True, more_count=count)

    if kind != "t1":
        return None

    if not tracker.can_add():
        return None

    body = (data.get("body") or "").strip()
    if not body:
        removal_reason = data.get("removal_reason") or data.get("body_html")
        if removal_reason:
            body = "[removed]"
        else:
            body = "[deleted]"

    author = data.get("author") or "[deleted]"
    score = data.get("score")

    node = CommentNode(body=body, author=author, score=score)
    tracker.record()

    if max_depth is not None and current_depth >= max_depth:
        return node

    replies = data.get("replies")
    if isinstance(replies, dict):
        children = replies.get("data", {}).get("children", [])
        for child in children:
            child_node = _parse_comment(
                child,
                current_depth=current_depth + 1,
                max_depth=max_depth,
                tracker=tracker,
            )
            if child_node is not None:
                node.children.append(child_node)

    return node
