"""
Heuristic label mapping for GitHub issues.

Maps existing GitHub labels -> type / priority / category.
These are HEURISTIC labels derived from keyword rules and defaults — NOT ground truth.
See docs/LABELING.md for full details and source breakdown.
"""
import pandas as pd

# Keywords that signal each type
TYPE_MAP = {
    "bug": [
        "bug", "type: bug", "kind/bug", "type:bug", "defect",
        "regression", "crash", "incorrect behavior", "broken",
    ],
    "feature": [
        "enhancement", "feature", "feature request", "new feature",
        "kind/feature", "type: enhancement", "type:enhancement",
        "improvement", "feature-request",
    ],
    "documentation": [
        "documentation", "docs", "doc", "readme",
        "type: docs", "type:docs", "wiki", "docstring",
    ],
    "question": [
        "question", "support", "help wanted", "type: question",
        "type:question", "discussion", "needs info", "need more info",
        "needs more information", "answer", "howto",
    ],
}

# Keywords that signal priority
PRIORITY_MAP = {
    "high": [
        "critical", "urgent", "p0", "p1", "regression", "crash",
        "blocker", "severity: critical", "priority: high",
        "high priority", "must fix", "breaking", "severity/critical",
    ],
    "low": [
        "minor", "good first issue", "p3", "p4", "trivial",
        "priority: low", "low priority", "nice to have", "low-priority",
    ],
    # "medium" -> default fallback
}

# Keywords for category
CATEGORY_MAP = {
    "ui": [
        "ui", "ux", "user interface", "frontend", "css", "style",
        "layout", "visual", "display", "render", "accessibility", "a11y",
    ],
    "performance": [
        "performance", "speed", "slow", "fast", "memory", "cpu",
        "timeout", "optimize", "perf", "latency", "bottleneck", "profiling",
    ],
    "build": [
        "build", "ci", "cd", "pipeline", "deploy", "install", "setup",
        "config", "configuration", "webpack", "vite", "docker",
        "packaging", "release", "publish",
    ],
    "api": [
        "api", "endpoint", "rest", "graphql", "request", "response",
        "http", "webhook", "client", "sdk", "interface",
    ],
    "security": [
        "security", "vulnerability", "auth", "authentication",
        "token", "csrf", "xss", "injection", "exploit", "cve", "secret",
    ],
}


def _match_keywords(label_list: list[str], keyword_map: dict) -> tuple[str | None, str | None]:
    """
    Return (category, source_type) where source_type is 'label_exact' if label matches
    a primary keyword directly, or 'keyword_rule' if matched by partial string match.
    """
    labels_lower = [lbl.lower().strip() for lbl in label_list]
    for category, keywords in keyword_map.items():
        for kw in keywords:
            for lbl in labels_lower:
                if lbl == kw:
                    return category, "label_exact"
                if kw in lbl:
                    return category, "keyword_rule"
    return None, None


def assign_type(labels: list[str]) -> tuple[str | None, str | None]:
    """Return (issue_type, source) or (None, None)."""
    return _match_keywords(labels, TYPE_MAP)


def assign_priority(labels: list[str]) -> tuple[str, str]:
    """Return (priority, source). Priority defaults to 'medium'."""
    val, src = _match_keywords(labels, PRIORITY_MAP)
    if val:
        return val, src
    return "medium", "default"


def assign_category(labels: list[str], text: str = "") -> tuple[str, str]:
    """
    Return (category, source).
    Try label keywords first; fall back to scanning issue text, then default to 'other'.
    """
    val, src = _match_keywords(labels, CATEGORY_MAP)
    if val:
        return val, src

    text_lower = text.lower()
    for category, keywords in CATEGORY_MAP.items():
        if any(kw in text_lower for kw in keywords):
            return category, "keyword_rule"

    return "other", "default"


def _parse_labels(raw: str) -> list[str]:
    """Split pipe-separated label string into a list."""
    if not isinstance(raw, str) or not raw.strip():
        return []
    return [x.strip() for x in raw.split("|") if x.strip()]


def apply_labels(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add issue_type, priority, category columns AND source tracking columns to df.
    Drops rows where issue_type is None.
    """
    df = df.copy()
    df["_labels"] = df["labels"].apply(_parse_labels)

    types_sources = df["_labels"].apply(assign_type)
    df["issue_type"] = [ts[0] for ts in types_sources]
    df["label_source_issue_type"] = [ts[1] for ts in types_sources]

    priorities_sources = df["_labels"].apply(assign_priority)
    df["priority"] = [ps[0] for ps in priorities_sources]
    df["label_source_priority"] = [ps[1] for ps in priorities_sources]

    categories_sources = df.apply(
        lambda r: assign_category(
            r["_labels"],
            str(r.get("title", "")) + " " + str(r.get("body", "")),
        ),
        axis=1,
    )
    df["category"] = [cs[0] for cs in categories_sources]
    df["label_source_category"] = [cs[1] for cs in categories_sources]

    df = df.drop(columns=["_labels"])
    before = len(df)
    df = df.dropna(subset=["issue_type"])
    dropped = before - len(df)
    if dropped:
        print(f"  Labeling: dropped {dropped} rows with no heuristic type label.")

    return df
