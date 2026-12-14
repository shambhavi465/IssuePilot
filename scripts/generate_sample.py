"""
Generate a bundled sample of GitHub issues for use as a fallback
when the GitHub API is rate-limited and Hugging Face is unavailable.

Produces data/sample_issues.csv with ~200 rows covering all label classes.
Run with:  python scripts/generate_sample.py
"""
import csv
import random
from pathlib import Path

random.seed(42)

ROOT = Path(__file__).parent.parent
OUT = ROOT / "data" / "sample_issues.csv"


# ---------------------------------------------------------------------------
# Issue templates organised by (type_label, priority_label, category_label)
# Labels are pipe-separated and use exact keywords from ml/labeling.py
# ---------------------------------------------------------------------------

TEMPLATES = [
    # ---- BUG / HIGH / UI --------------------------------------------------
    ("TypeError in render when prop is null",
     "Passing null to the component causes a TypeError in the render method. Steps to reproduce: 1. Mount component with null prop. 2. See error.",
     "bug|critical|ui", "facebook/react"),
    ("Button click handler fires twice on mobile",
     "On iOS Safari the onClick handler fires twice for every tap. Happens consistently on iPhone 13.",
     "bug|crash|ui", "facebook/react"),
    ("Dropdown menu overflows viewport on small screens",
     "The dropdown clips outside the visible area on screens narrower than 360px.",
     "bug|ui", "microsoft/vscode"),
    ("Dark mode toggle resets to light on page refresh",
     "The dark mode preference is not persisted. Every page refresh resets the theme to light.",
     "bug|ui", "microsoft/vscode"),
    ("Modal dialog not accessible via keyboard",
     "Cannot reach modal close button with Tab key. Focus trap is not implemented.",
     "bug|critical|ui", "facebook/react"),

    # ---- BUG / HIGH / PERFORMANCE -----------------------------------------
    ("Memory leak when subscribing to events without cleanup",
     "Adding event listeners in useEffect without returning a cleanup function causes memory growth.",
     "bug|critical|performance", "facebook/react"),
    ("Query takes 30s on datasets with 100k rows",
     "The groupby operation scales O(n^2) on large frames. Profile attached.",
     "bug|urgent|performance", "pandas-dev/pandas"),
    ("CPU spikes to 100% when rendering large lists",
     "Virtualization is not applied to lists with >5000 items. The main thread blocks.",
     "bug|critical|performance", "microsoft/vscode"),
    ("DataFrame.apply is 10x slower than equivalent loop",
     "apply() with a Python lambda is unexpectedly slower than a manual for-loop for small frames.",
     "bug|performance", "pandas-dev/pandas"),
    ("startup time regression in v1.80",
     "Extension host startup regressed from 800ms to 2.4s in the latest release.",
     "bug|regression|performance", "microsoft/vscode"),

    # ---- BUG / HIGH / API -------------------------------------------------
    ("REST endpoint returns 500 for valid JWT token",
     "The /api/user endpoint returns HTTP 500 when Authorization header contains a valid JWT. Logs show KeyError.",
     "bug|critical|api", "microsoft/vscode"),
    ("Pagination cursor becomes invalid after item deletion",
     "Deleting an item mid-pagination causes the cursor to skip or duplicate items on the next page.",
     "bug|urgent|api", "scikit-learn/scikit-learn"),
    ("API rate limit headers missing from responses",
     "X-RateLimit-Remaining and X-RateLimit-Reset headers are absent from all responses.",
     "bug|api", "pandas-dev/pandas"),
    ("fit() raises ValueError for single-class input",
     "Calling fit() with a y array that has only one unique class raises ValueError instead of a descriptive error.",
     "bug|critical|api", "scikit-learn/scikit-learn"),
    ("predict_proba returns negative values for edge cases",
     "predict_proba occasionally returns values slightly below 0 due to floating point, violating probability bounds.",
     "bug|api", "scikit-learn/scikit-learn"),

    # ---- BUG / HIGH / SECURITY --------------------------------------------
    ("XSS vulnerability in markdown renderer",
     "User-supplied markdown containing <script> tags is rendered without sanitization.",
     "bug|critical|security", "facebook/react"),
    ("Auth token logged in plaintext in debug output",
     "The Bearer token appears in stdout when DEBUG=true. This is a security issue.",
     "bug|security|urgent", "microsoft/vscode"),
    ("CSRF protection bypassed via CORS preflight",
     "Same-site cookie flag is not set, allowing cross-origin state mutation.",
     "bug|critical|security", "facebook/react"),

    # ---- BUG / MEDIUM / BUILD ---------------------------------------------
    ("npm install fails on Node 20 with peer dependency conflict",
     "Installing with Node 20 produces ERESOLVE errors for react-dom peer dependency.",
     "bug|build", "facebook/react"),
    ("Docker build fails when COPY step has wrong context",
     "The Dockerfile copies from a path that doesn't exist in CI because of a missing entry in .dockerignore.",
     "bug|build", "microsoft/vscode"),
    ("CI pipeline fails on Windows due to line endings",
     "Tests pass on Linux but fail on Windows because of CRLF vs LF differences in fixture files.",
     "bug|build", "pandas-dev/pandas"),
    ("setup.py bdist_wheel fails with Python 3.12",
     "Building the wheel breaks because distutils was removed in Python 3.12.",
     "bug|build", "scikit-learn/scikit-learn"),
    ("pytest --cov breaks when tests are run in parallel",
     "Using pytest-xdist with coverage reporting causes MissingDataWarning.",
     "bug|build", "scikit-learn/scikit-learn"),

    # ---- BUG / MEDIUM / OTHER ---------------------------------------------
    ("Exception message is not user-friendly on invalid input",
     "Passing a string where int is expected raises KeyError instead of a meaningful message.",
     "bug", "pandas-dev/pandas"),
    ("Log timestamps are in UTC but displayed as local time",
     "All log entries show UTC timestamps but the UI renders them without timezone conversion.",
     "bug", "microsoft/vscode"),
    ("Copy-to-clipboard doesn't work in Firefox",
     "navigator.clipboard.writeText() silently fails in Firefox without https.",
     "bug", "facebook/react"),
    ("Search returns no results for queries with dashes",
     "Searching for 'my-variable' returns empty results. Tokenization strips hyphens.",
     "bug", "microsoft/vscode"),
    ("NaN propagation is inconsistent between operations",
     "Some aggregations silently drop NaN; others propagate it. The behavior is undocumented.",
     "bug", "pandas-dev/pandas"),

    # ---- BUG / LOW --------------------------------------------------------
    ("Typo in error message: 'occured' should be 'occurred'",
     "Minor spelling mistake in error string at line 42 of utils.py.",
     "bug|minor", "scikit-learn/scikit-learn"),
    ("Changelog missing entry for v0.5.2 hotfix",
     "The hotfix release was not documented in CHANGELOG.md.",
     "bug|minor", "pandas-dev/pandas"),
    ("Tooltip flickers when mouse moves quickly",
     "The tooltip briefly appears and disappears when the cursor is moved across the trigger area fast.",
     "bug|minor|ui", "microsoft/vscode"),

    # ---- FEATURE / HIGH / UI ----------------------------------------------
    ("Add dark mode support across all panels",
     "The application only supports light mode. Please add a dark theme that respects system preference.",
     "enhancement|ui", "microsoft/vscode"),
    ("Resizable sidebar panels",
     "Allow users to drag the border between panels to resize them. Similar to VS Code's default panel resizing.",
     "enhancement|ui|feature request", "microsoft/vscode"),
    ("Add keyboard shortcuts for all common actions",
     "Power users rely on keyboard navigation. Please expose shortcuts for search, save, run, and git actions.",
     "enhancement|ui", "microsoft/vscode"),
    ("Inline diff view for code review",
     "Side-by-side diff is hard to parse on narrow displays. Add an inline single-column diff mode.",
     "enhancement|ui|feature request", "microsoft/vscode"),
    ("Syntax highlighting for additional languages",
     "Add support for Zig, V, and Gleam syntax highlighting via TextMate grammar files.",
     "enhancement|ui", "microsoft/vscode"),

    # ---- FEATURE / MEDIUM / API -------------------------------------------
    ("Add batch prediction endpoint",
     "Currently only single-item prediction is supported. A /predict/batch endpoint would reduce round trips.",
     "enhancement|api|feature request", "scikit-learn/scikit-learn"),
    ("Support async request handling",
     "Long-running operations block the thread. Expose an async variant that returns a job ID.",
     "enhancement|api", "scikit-learn/scikit-learn"),
    ("Add pagination to list endpoints",
     "The /issues endpoint returns all items at once. Add cursor-based pagination.",
     "enhancement|api|feature request", "pandas-dev/pandas"),
    ("GraphQL API for flexible querying",
     "The REST API requires multiple roundtrips. A GraphQL layer would let clients fetch only needed fields.",
     "enhancement|api", "facebook/react"),
    ("Add webhook support for issue state changes",
     "Allow external services to subscribe to events via webhooks instead of polling.",
     "enhancement|api|feature request", "microsoft/vscode"),

    # ---- FEATURE / MEDIUM / PERFORMANCE -----------------------------------
    ("Lazy-load heavy modules on demand",
     "Several large dependencies are loaded at startup. Code-split them so they load only when used.",
     "enhancement|performance|feature request", "facebook/react"),
    ("Add streaming support for large dataset exports",
     "Exporting 1M rows currently loads everything into memory. Stream the response instead.",
     "enhancement|performance", "pandas-dev/pandas"),
    ("Memoize expensive computed properties",
     "Some derived properties are recomputed on every render even when inputs are unchanged.",
     "enhancement|performance|feature request", "facebook/react"),

    # ---- FEATURE / MEDIUM / BUILD -----------------------------------------
    ("Publish ESM and CJS bundles separately",
     "Bundlers have to parse both formats. Publishing separate bundles would reduce build size.",
     "enhancement|build|feature request", "facebook/react"),
    ("Add pre-commit hooks for formatting and linting",
     "Enforce black, flake8, and isort on commit so CI doesn't fail on style issues.",
     "enhancement|build", "scikit-learn/scikit-learn"),
    ("Dockerize the dev environment",
     "New contributors spend hours setting up dependencies. A docker-compose for development would help.",
     "enhancement|build|feature request", "pandas-dev/pandas"),
    ("Publish nightly builds to TestPyPI",
     "Allow early adopters to test unreleased changes without building from source.",
     "enhancement|build", "scikit-learn/scikit-learn"),

    # ---- FEATURE / LOW ----------------------------------------------------
    ("Add confetti animation on successful submission",
     "A small delight animation on form submit would improve the user experience.",
     "enhancement|nice to have|ui", "facebook/react"),
    ("Print-friendly stylesheet",
     "Add a @media print stylesheet so users can print issue reports cleanly.",
     "enhancement|nice to have|ui", "microsoft/vscode"),
    ("Export metrics as Prometheus endpoint",
     "Expose application metrics in Prometheus format at /metrics for integration with Grafana.",
     "enhancement|nice to have|api", "scikit-learn/scikit-learn"),

    # ---- FEATURE / SECURITY -----------------------------------------------
    ("Add Content-Security-Policy header",
     "The application does not set a CSP header, leaving it open to XSS attacks.",
     "enhancement|security|feature request", "facebook/react"),
    ("Support OAuth2 PKCE flow",
     "Mobile clients need the PKCE flow to avoid storing client secrets.",
     "enhancement|security|authentication|feature request", "microsoft/vscode"),

    # ---- DOCUMENTATION / HIGH ---------------------------------------------
    ("Migration guide from v1 to v2 is missing",
     "The v2 release introduced breaking API changes but the docs have no migration guide.",
     "documentation|urgent", "scikit-learn/scikit-learn"),
    ("Getting started tutorial returns 404",
     "The link to the beginner tutorial in the README 404s. The page was moved.",
     "documentation|critical", "pandas-dev/pandas"),
    ("API reference is outdated for v2.0 endpoints",
     "The API docs still describe v1 request/response shapes. Several fields are wrong.",
     "documentation|urgent|api", "microsoft/vscode"),

    # ---- DOCUMENTATION / MEDIUM -------------------------------------------
    ("Add docstrings to all public functions",
     "Many public functions lack docstrings, making IDE tooltip support and sphinx builds incomplete.",
     "documentation|docs", "scikit-learn/scikit-learn"),
    ("Document environment variable configuration",
     "All supported environment variables should be listed in the docs with their defaults.",
     "documentation|docs", "microsoft/vscode"),
    ("Add examples to README",
     "The README explains what the project does but lacks runnable code examples.",
     "documentation|docs", "pandas-dev/pandas"),
    ("Improve inline comments in preprocess.py",
     "The text cleaning logic is hard to follow without comments explaining each regex step.",
     "documentation|docs", "scikit-learn/scikit-learn"),
    ("Add architecture diagram to contributing guide",
     "New contributors don't understand how components interact. A diagram would help.",
     "documentation|docs", "facebook/react"),
    ("Document the rate limiting policy",
     "The API throttles requests but the limits are not documented anywhere.",
     "documentation|docs|api", "microsoft/vscode"),
    ("Translate README to Spanish",
     "Many users are Spanish-speaking. A Spanish README would lower the barrier to entry.",
     "documentation|docs", "pandas-dev/pandas"),
    ("Add changelog entry format guide",
     "Contributors are unsure how to format CHANGELOG entries. Add a template.",
     "documentation|docs", "scikit-learn/scikit-learn"),
    ("Document testing strategy and how to run tests locally",
     "The contributing guide doesn't explain how to run unit vs integration tests.",
     "documentation|docs", "facebook/react"),
    ("Fix broken anchor links in API reference",
     "Several section links in the API reference page point to non-existent anchors.",
     "documentation|docs", "microsoft/vscode"),

    # ---- DOCUMENTATION / LOW ----------------------------------------------
    ("Spelling errors in CONTRIBUTING.md",
     "There are several typos in the Contributing guide.",
     "documentation|minor|docs", "pandas-dev/pandas"),
    ("README badge links are broken",
     "The CI badge in the README links to the old GitHub Actions URL.",
     "documentation|minor|docs", "scikit-learn/scikit-learn"),

    # ---- QUESTION / GENERAL -----------------------------------------------
    ("How do I configure the proxy settings?",
     "I'm behind a corporate proxy. Where do I set HTTP_PROXY and HTTPS_PROXY for this tool?",
     "question|support", "microsoft/vscode"),
    ("What is the recommended way to handle authentication?",
     "I've read the docs but I'm not sure whether to use JWT or session cookies for this use case.",
     "question|help wanted", "facebook/react"),
    ("Why does training accuracy differ between runs?",
     "Each training run gives slightly different accuracy despite setting random_state=42.",
     "question|support", "scikit-learn/scikit-learn"),
    ("How to configure multiple output formats?",
     "I need to produce both JSON and CSV from the same pipeline. Is there a recommended approach?",
     "question|support", "pandas-dev/pandas"),
    ("Is there a roadmap for v3?",
     "I'd like to plan migration timing. Is there a public roadmap or release schedule?",
     "question|discussion", "facebook/react"),
    ("How to do cross-validation with custom scorer?",
     "I have a domain-specific metric. How do I pass it to cross_val_score?",
     "question|help wanted", "scikit-learn/scikit-learn"),
    ("Why is concat slower than merge for large frames?",
     "For my use-case pd.concat takes 3x longer than pd.merge. Is this expected?",
     "question|support|performance", "pandas-dev/pandas"),
    ("Can I use this offline?",
     "My deployment environment has no internet access. Does the app support fully offline operation?",
     "question|support", "microsoft/vscode"),
    ("How to suppress specific warnings from sklearn?",
     "ConvergenceWarning spam makes logs unreadable. What is the correct way to suppress it?",
     "question|help wanted", "scikit-learn/scikit-learn"),
    ("Is there a plugin API?",
     "I'd like to extend the tool with custom functionality. Is there an official plugin API?",
     "question|discussion", "microsoft/vscode"),
    ("How to profile memory usage of a DataFrame?",
     "I need to find memory bottlenecks. What tools work best with pandas?",
     "question|support|performance", "pandas-dev/pandas"),
    ("What Python versions are supported?",
     "The README doesn't specify. Which Python versions are officially supported and tested?",
     "question|support", "scikit-learn/scikit-learn"),
    ("How do hooks differ from class lifecycle methods?",
     "Coming from class components, I'm confused about the equivalents of componentWillUnmount.",
     "question|help wanted", "facebook/react"),
    ("Can I use TypeScript with this?",
     "Is there a TypeScript types package or first-class TS support planned?",
     "question|discussion", "microsoft/vscode"),
    ("How to implement undo/redo with hooks?",
     "I need command history. Is there a pattern or library recommended for undo/redo with React hooks?",
     "question|help wanted", "facebook/react"),
    ("What does the balanced class_weight option actually do?",
     "I'm using class_weight='balanced' but I'm not sure what it sets the weights to. Can you explain?",
     "question|support", "scikit-learn/scikit-learn"),
    ("How to configure Git to use SSH inside WSL?",
     "My SSH keys are in Windows but I'm running in WSL2. How do I share the SSH agent?",
     "question|help wanted", "microsoft/vscode"),
    ("Is there a community forum or Discord?",
     "Where is the best place to ask questions and discuss ideas beyond GitHub issues?",
     "question|discussion", "pandas-dev/pandas"),
]


# ---------------------------------------------------------------------------
# Write CSV
# ---------------------------------------------------------------------------

def main():
    ROOT.joinpath("data").mkdir(exist_ok=True)
    rows = []
    for i, (title, body, labels, repo) in enumerate(TEMPLATES, start=1):
        rows.append({
            "number":     i,
            "title":      title,
            "body":       body,
            "labels":     labels,
            "repo":       repo,
            "created_at": f"2024-0{(i % 9) + 1}-{(i % 28) + 1:02d}T00:00:00Z",
            "url":        f"https://github.com/{repo}/issues/{i}",
        })

    # Shuffle so classes are interleaved (good for reproducibility checks)
    random.shuffle(rows)

    with open(OUT, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f, fieldnames=["number", "title", "body", "labels", "repo", "created_at", "url"]
        )
        writer.writeheader()
        writer.writerows(rows)

    print(f"Generated {len(rows)} sample issues -> {OUT}")


if __name__ == "__main__":
    main()
