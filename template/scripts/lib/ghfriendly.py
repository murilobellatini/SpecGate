"""Plain-words explanations for the gh errors that really mean 'GitHub is limiting you'."""

from __future__ import annotations

LIMIT_WORDS = ("rate limit", "unknown owner type", "secondary rate", "abuse detection")


def explain(stderr: str) -> str:
    """Return the gh error with a hint when it is a rate limit (gh also reports one as `unknown owner type`)."""
    text = (stderr or "").strip()
    if any(word in text.lower() for word in LIMIT_WORDS):
        return f"{text}\nGitHub is probably limiting your API calls. Wait a few minutes and run it again; `scripts/dev.sh board limits` shows what is left (docs: FAQ, rate limits)."
    return text
