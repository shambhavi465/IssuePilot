"""
Fetch GitHub issues from popular public repos and save to data/issues.csv.

Fallback chain:
  1. GitHub REST API (unauthenticated; set GITHUB_TOKEN env var for higher limits)
  2. Hugging Face 'codeparrot/github-issues' dataset  (needs: pip install datasets)
  3. Bundled sample CSV at data/sample_issues.csv

Run with:  python scripts/fetch_data.py
"""
import os
import sys
import time
import requests
import pandas as pd
from pathlib import Path

ROOT = Path(__file__).parent.parent
DATA_DIR = ROOT / "data"
OUT_CSV = DATA_DIR / "issues.csv"
SAMPLE_CSV = DATA_DIR / "sample_issues.csv"

# Repos to fetch from (order matters for rate-limit fallback)
REPOS = [
    "pandas-dev/pandas",
    "scikit-learn/scikit-learn",
    "facebook/react",
    "microsoft/vscode",
]

GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "")
HEADERS = ({"Authorization": f"token {GITHUB_TOKEN}", "Accept": "application/vnd.github.v3+json"}
           if GITHUB_TOKEN
           else {"Accept": "application/vnd.github.v3+json"})

TARGET_TOTAL = 2000   # stop when we have this many issues across all repos
PER_PAGE = 100
MAX_PAGES_PER_REPO = 8  # 800 issues max per repo before moving on


# ---------------------------------------------------------------------------
# Source 1: GitHub REST API
# ---------------------------------------------------------------------------

def fetch_repo_issues(repo: str, max_pages: int = MAX_PAGES_PER_REPO):
    """
    Yield issue rows from one repo. Skips pull requests.
    Returns (list_of_rows, was_rate_limited).
    """
    issues = []
    rate_limited = False

    for page in range(1, max_pages + 1):
        url = f"https://api.github.com/repos/{repo}/issues"
        params = {"state": "all", "per_page": PER_PAGE, "page": page}
        try:
            resp = requests.get(url, headers=HEADERS, params=params, timeout=20)
        except requests.RequestException as e:
            print(f"  Network error on {repo} page {page}: {e}")
            break

        if resp.status_code in (403, 429):
            print(f"  Rate limited on {repo} (page {page}). HTTP {resp.status_code}.")
            rate_limited = True
            break
        if resp.status_code != 200:
            print(f"  Unexpected status {resp.status_code} for {repo}. Skipping.")
            break

        data = resp.json()
        if not data:
            break  # no more pages

        for item in data:
            if "pull_request" in item:   # skip PRs
                continue
            labels = [lbl["name"] for lbl in item.get("labels", [])]
            issues.append({
                "number":     item["number"],
                "title":      item.get("title", "") or "",
                "body":       (item.get("body", "") or "")[:3000],  # cap raw body
                "labels":     "|".join(labels),
                "repo":       repo,
                "created_at": item.get("created_at", ""),
                "url":        item.get("html_url", ""),
            })

        print(f"  {repo}  page {page:2d}: {len(data):3d} items  ({len(issues)} issues so far)")
        time.sleep(0.4)  # stay polite to the API

        if len(issues) >= 750:
            break  # enough from one repo

    return issues, rate_limited


def fetch_from_github():
    all_issues = []
    for repo in REPOS:
        if len(all_issues) >= TARGET_TOTAL:
            break
        print(f"\nFetching {repo} ...")
        issues, was_rate_limited = fetch_repo_issues(repo)
        all_issues.extend(issues)
        if was_rate_limited and len(all_issues) < 200:
            print("Rate limited too early; trying Hugging Face fallback.")
            return None  # signal failure
        elif was_rate_limited:
            print("Rate limited but have enough issues; continuing.")
            break
    return pd.DataFrame(all_issues) if all_issues else None


# ---------------------------------------------------------------------------
# Source 2: Hugging Face dataset
# ---------------------------------------------------------------------------

def fetch_from_huggingface(max_rows: int = 2500):
    try:
        from datasets import load_dataset  # type: ignore
    except ImportError:
        print("  'datasets' package not installed. Skipping HuggingFace fallback.")
        return None

    print("Trying Hugging Face dataset 'codeparrot/github-issues' ...")
    try:
        ds = load_dataset(
            "codeparrot/github-issues",
            split="train",
            streaming=True,
            trust_remote_code=True,
        )
        rows = []
        for item in ds:
            raw_labels = item.get("labels", [])
            if isinstance(raw_labels, list):
                label_str = "|".join(str(l) for l in raw_labels)
            else:
                label_str = str(raw_labels)

            rows.append({
                "number":     item.get("issue_id", 0),
                "title":      item.get("title", "") or "",
                "body":       (item.get("body", "") or "")[:3000],
                "labels":     label_str,
                "repo":       item.get("repo", "unknown"),
                "created_at": item.get("created_at", ""),
                "url":        item.get("url", ""),
            })
            if len(rows) >= max_rows:
                break

        print(f"  Loaded {len(rows)} issues from Hugging Face.")
        return pd.DataFrame(rows)
    except Exception as e:
        print(f"  HuggingFace fetch failed: {e}")
        return None


# ---------------------------------------------------------------------------
# Source 3: Bundled sample
# ---------------------------------------------------------------------------

def load_bundled_sample():
    if not SAMPLE_CSV.exists():
        print(f"  Bundled sample not found at {SAMPLE_CSV}.")
        print("  Run: python scripts/generate_sample.py first.")
        return None
    print(f"Using bundled sample CSV: {SAMPLE_CSV}")
    return pd.read_csv(SAMPLE_CSV)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    DATA_DIR.mkdir(exist_ok=True)

    if GITHUB_TOKEN:
        print(f"Using GITHUB_TOKEN (authenticated).")
    else:
        print("No GITHUB_TOKEN — using unauthenticated API (60 req/hr limit).")

    # ---- Try GitHub --------------------------------------------------------
    print("\n=== Source 1: GitHub REST API ===")
    df = fetch_from_github()
    if df is not None and len(df) >= 200:
        df.to_csv(OUT_CSV, index=False)
        print(f"\nSaved {len(df)} issues from GitHub API -> {OUT_CSV}")
        return

    # ---- Try HuggingFace --------------------------------------------------
    print("\n=== Source 2: Hugging Face dataset ===")
    df = fetch_from_huggingface()
    if df is not None and len(df) >= 200:
        df.to_csv(OUT_CSV, index=False)
        print(f"\nSaved {len(df)} issues from HuggingFace -> {OUT_CSV}")
        return

    # ---- Try bundled sample -----------------------------------------------
    print("\n=== Source 3: Bundled sample CSV ===")
    df = load_bundled_sample()
    if df is not None and len(df) > 0:
        df.to_csv(OUT_CSV, index=False)
        print(f"\nSaved {len(df)} sample issues -> {OUT_CSV}")
        return

    print("\nERROR: Could not obtain any issue data. Exiting.")
    sys.exit(1)


if __name__ == "__main__":
    main()
