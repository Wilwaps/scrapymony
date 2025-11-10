"""Shared formatting helpers for Analicer Bot."""

from __future__ import annotations

import re

__all__ = ["escape_markdown_v2"]


_MARKDOWN_ESCAPE_CHARS = r"_*[]()~`>#+-=|{}.!"
_ESCAPE_PATTERN = re.compile(f"([\\{re.escape(_MARKDOWN_ESCAPE_CHARS)}])")


def escape_markdown_v2(text: str) -> str:
    """Escape MarkdownV2 reserved characters."""
    return _ESCAPE_PATTERN.sub(r"\\\\\\1", text)
