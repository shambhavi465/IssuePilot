"""
Text cleaning utilities for GitHub issue title + body.

Strips code, URLs, markdown noise, and optional title prefixes before TF-IDF vectorization.
"""
import re

# Truncate body to this many chars before cleaning (keeps very long issues manageable)
MAX_BODY_CHARS = 1500

# Regex pattern for common issue title prefixes that leak category/type
PREFIX_PATTERN = re.compile(
    r"^(?:"
    r"\[?\b(?:bug|enh|enhancement|feature|doc|docs|documentation|tst|test|tests|fix|bld|build|req|request|style|perf|performance|ci|api|sec|security)\b\]?[:\s-]+"
    r"|\[(bug|enh|feature|doc|docs|tst|fix|bld|perf|ci|api|sec)\]\s*"
    r"|feature\s+request[:\s-]+"
    r")+",
    re.IGNORECASE,
)


def detect_prefix(title: str) -> str | None:
    """Return matching title prefix if present, else None."""
    if not title:
        return None
    match = PREFIX_PATTERN.match(title.strip())
    return match.group(0).strip() if match else None


def clean_text(title: str, body: str, strip_prefixes: bool = True) -> str:
    """
    Return a single cleaned string from a GitHub issue title and body.

    Steps:
    1. Strip title prefix if strip_prefixes=True
    2. Truncate body
    3. Combine title (repeated for weight) + body
    4. Strip fenced code blocks (```...```)
    5. Strip inline code (`...`)
    6. Strip URLs
    7. Strip HTML tags
    8. Strip markdown symbols (#, *, _, ~, >, -, |, [, ])
    9. Lowercase + collapse whitespace
    """
    title = title or ""
    body = (body or "")[:MAX_BODY_CHARS]

    if strip_prefixes:
        title = PREFIX_PATTERN.sub("", title.strip()).strip()

    # Give title slightly more weight by repeating it
    combined = f"{title} {title} {body}"

    # Remove fenced code blocks (multi-line)
    combined = re.sub(r"```[\s\S]*?```", " ", combined)
    # Remove inline code
    combined = re.sub(r"`[^`\n]+`", " ", combined)
    # Remove URLs
    combined = re.sub(r"https?://\S+", " ", combined)
    # Remove HTML tags
    combined = re.sub(r"<[^>]+>", " ", combined)
    # Remove markdown punctuation / symbols
    combined = re.sub(r"[#*_~>\-\[\]|\\^{}()]+", " ", combined)
    # Lowercase
    combined = combined.lower()
    # Collapse all whitespace
    combined = re.sub(r"\s+", " ", combined).strip()

    return combined
