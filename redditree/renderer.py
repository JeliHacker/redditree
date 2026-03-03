"""Render parsed thread trees as ASCII output."""

from __future__ import annotations

import re
import textwrap
from typing import Iterable, List

from .parser import CommentNode, ThreadTree

_WHITESPACE_RE = re.compile(r"\s+")


def render_thread(
    thread: ThreadTree,
    *,
    full: bool = False,
    width: int = 80,
) -> str:
    """Return an ASCII representation of the thread."""

    header = _format_header(thread)
    lines: List[str] = [header]

    for index, comment in enumerate(thread.comments):
        lines.extend(
            _render_comment(
                comment,
                prefix="",
                is_last=index == len(thread.comments) - 1,
                full=full,
                width=width,
            )
        )

    return "\n".join(lines)


def _format_header(thread: ThreadTree) -> str:
    user = _format_author(thread.author)
    score = _format_score(thread.score)
    return f"[{thread.title}] ({user}, {score})"


def _render_comment(
    node: CommentNode,
    *,
    prefix: str,
    is_last: bool,
    full: bool,
    width: int,
) -> List[str]:
    connector = "└──" if is_last else "├──"
    line = f"{prefix}{connector} {_format_comment_line(node, full=full, width=width)}"
    lines = [line]

    if node.children:
        next_prefix = f"{prefix}    " if is_last else f"{prefix}│   "
        for index, child in enumerate(node.children):
            lines.extend(
                _render_comment(
                    child,
                    prefix=next_prefix,
                    is_last=index == len(node.children) - 1,
                    full=full,
                    width=width,
                )
            )

    return lines


def _format_comment_line(node: CommentNode, *, full: bool, width: int) -> str:
    text = _prepare_body(node.body, full=full, width=width)
    if node.is_more:
        return text

    user = _format_author(node.author)
    score = _format_score(node.score)
    return f"{text} ({user}, {score})"


def _prepare_body(body: str, *, full: bool, width: int) -> str:
    normalized = _WHITESPACE_RE.sub(" ", body or "").strip()
    if not normalized:
        normalized = "[no text]"

    if full:
        return normalized

    truncated_width = max(10, width)
    try:
        return textwrap.shorten(normalized, width=truncated_width, placeholder="...")
    except ValueError:
        return normalized


def _format_author(author: str | None) -> str:
    name = author or "[unknown]"
    return f"u/{name}"


def _format_score(score: int | None) -> str:
    if score is None:
        return "? pts"
    label = "pt" if abs(score) == 1 else "pts"
    return f"{score} {label}"
