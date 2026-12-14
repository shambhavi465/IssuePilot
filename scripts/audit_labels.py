"""
Generate docs/LABELING.md with exact counts and lineage breakdown from data/issues.csv.
"""
import sys
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from ml.labeling import apply_labels, TYPE_MAP, PRIORITY_MAP, CATEGORY_MAP
from ml.preprocess import detect_prefix

DATA_CSV = ROOT / "data" / "issues.csv"
DOCS_DIR = ROOT / "docs"
OUT_MD = DOCS_DIR / "LABELING.md"


def main():
    DOCS_DIR.mkdir(exist_ok=True)

    df = pd.read_csv(DATA_CSV)
    df["title"] = df["title"].fillna("")
    df["body"] = df["body"].fillna("")

    # Check title prefix leakage counts by repo
    df["prefix"] = df["title"].apply(detect_prefix)
    prefix_counts = df.groupby(["repo", df["prefix"].notna()]).size().unstack(fill_value=0)
    if True in prefix_counts.columns:
        prefix_counts["has_prefix_pct"] = (prefix_counts[True] / (prefix_counts[True] + prefix_counts[False]) * 100).round(1)

    df_labeled = apply_labels(df)

    # Generate markdown content
    md = []
    md.append("# IssuePilot — Heuristic Label Documentation & Source Lineage\n")
    md.append("> [!IMPORTANT]\n")
    md.append("> All labels in this dataset are **heuristic labels** derived from GitHub repository labels and keyword rules, NOT human ground truth.\n")

    md.append("\n## 1. Title Prefix Leakage Audit\n")
    md.append("Prefixes such as `BUG:`, `[BUG]`, `ENH:`, `[DOCS]` in issue titles can leak label identity to TF-IDF vectorizers.\n\n")
    md.append("### Prefix Prevalence by Repository\n\n")
    md.append("| Repository | Issues Total | Has Title Prefix | Prefix % |\n")
    md.append("|---|---|---|---|\n")

    for repo, row in prefix_counts.iterrows():
        has_p = row.get(True, 0)
        no_p = row.get(False, 0)
        tot = has_p + no_p
        pct = round((has_p / tot) * 100, 1) if tot > 0 else 0
        md.append(f"| `{repo}` | {tot} | {has_p} | {pct}% |\n")

    # Task Breakdown Tables
    tasks = [
        ("issue_type", TYPE_MAP, "None (dropped)"),
        ("priority", PRIORITY_MAP, "'medium'"),
        ("category", CATEGORY_MAP, "'other'"),
    ]

    for task, mapping, default_desc in tasks:
        md.append(f"\n---\n\n## 2. Task: `{task}` Label Lineage\n\n")
        md.append(f"**Fallback Rule**: Rows without matching label keywords default to {default_desc}.\n\n")

        # Source breakdown table
        src_col = f"label_source_{task}"
        breakdown = df_labeled.groupby([task, src_col]).size().unstack(fill_value=0)

        md.append("### Source Breakdown Count\n\n")
        cols = [c for c in ["label_exact", "keyword_rule", "default"] if c in breakdown.columns]
        header = "| Class | " + " | ".join(cols) + " | Total |\n"
        sep = "|---|" + "|---" * len(cols) + "|---|\n"
        md.append(header)
        md.append(sep)

        for label_val, row in breakdown.iterrows():
            counts_str = " | ".join(str(row.get(c, 0)) for c in cols)
            tot = row.sum()
            md.append(f"| `{label_val}` | {counts_str} | **{tot}** |\n")

        md.append("\n### Keyword Mapping Rules\n\n")
        md.append("| Class | Keywords / Patterns |\n")
        md.append("|---|---|\n")
        for cls, kws in mapping.items():
            kw_str = ", ".join(f"`{k}`" for k in kws[:8])
            if len(kws) > 8:
                kw_str += f" (+{len(kws)-8} more)"
            md.append(f"| `{cls}` | {kw_str} |\n")

    md.append("\n---\n\n## 3. Key Limitations & Weak-Label Assumptions\n\n")
    md.append("1. **Priority Default Imbalance**: ~90% of issues in open-source repositories do not possess explicit priority labels (`p0`, `critical`, etc.), causing priority labels to default to `medium`.\n")
    md.append("2. **Category Text Fallback Leakage**: When no category GitHub label exists, category rules scan the issue title and body for keywords (`ui`, `api`, `performance`, `security`, `build`). This means the label rule uses text signals, which overlaps with model inputs.\n")
    md.append("3. **Single Label per Issue**: GitHub issues can have multiple tags, but IssuePilot assigns a single deterministic class per task.\n")

    OUT_MD.write_text("".join(md), encoding="utf-8")
    print(f"Generated {OUT_MD}")


if __name__ == "__main__":
    main()
