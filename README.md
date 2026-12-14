# IssuePilot — Explainable ML GitHub Issue Auto-Triage Tool

IssuePilot is an explainable machine learning system designed to automate GitHub issue triage. Given an issue title and body text, IssuePilot predicts issue type, priority, and category, discovers potential duplicate issues, and provides linear feature weight explanations for every prediction.

---

## 🏛️ System Architecture

```
                      +----------------------------------+
                      |         React / Vite UI          |
                      | (Triage, Metrics & Experiments)  |
                      +----------------------------------+
                                        |
                            POST /predict  | GET /metrics | GET /experiments
                                        v
                      +----------------------------------+
                      |         FastAPI Backend          |
                      +----------------------------------+
                                        |
                 +----------------------+----------------------+
                 |                      |                      |
                 v                      v                      v
        +------------------+   +------------------+   +------------------+
        |  TF-IDF Vector   |   | Linear Classifier|   | Cosine Similarity|
        | (Prefix Stripped)|   | (Coef Explanation|   | (Duplicate Match)|
        +------------------+   +------------------+   +------------------+
```

---

## 🏷️ Heuristic Label Lineage & Audit

> [!IMPORTANT]
> All targets in this dataset are **heuristic labels** derived from GitHub issue labels and keyword rules, NOT human ground truth. Full mapping rules and source breakdown counts are documented in [`docs/LABELING.md`](docs/LABELING.md).

### Title Prefix Leakage Audit
Prefixes such as `BUG:`, `[BUG]`, `ENH:`, `[DOCS]` in issue titles can leak target label identity to TF-IDF vectorizers.

- **Prevalence by Repository**:
  - `pandas-dev/pandas`: 77.6% titles had category/type prefixes.
  - `facebook/react`: 52.0% titles had category/type prefixes.
  - `scikit-learn/scikit-learn`: 23.8% titles had category/type prefixes.
  - `microsoft/vscode`: 7.6% titles had category/type prefixes.

- **Stripping Impact (LogisticRegression Macro F1)**:
  - Default preprocessing (`strip_prefixes=True`) strips title noise before vectorization.
  - `issue_type`: **0.9380** (with stripping) vs **0.9412** (raw unstripped)
  - `priority`: **0.7767** (with stripping) vs **0.7767** (raw unstripped)
  - `category`: **0.3110** (with stripping) vs **0.3110** (raw unstripped)

---

## 📊 Honest Evaluation & Benchmarks

All models were evaluated using 80/20 train/test split and **5-Fold Stratified Cross-Validation** (with TF-IDF vectorizers fitted strictly inside each training fold to prevent leakage).

### Majority Class Baseline vs Test Performance

| Task | Majority Class | Baseline Accuracy | Test Accuracy | 5-Fold CV Macro F1 (Mean ± Std) |
|---|---|---|---|---|
| **`issue_type`** | `bug` (70.6%) | 70.6% | **95.8%** | **0.8632 ± 0.0812** |
| **`priority`** | `medium` (89.4%) | 89.4% | **93.7%** | **0.9058 ± 0.0554** |
| **`category`** | `ui` (63.7%) | 63.7% | **54.2%** | **0.2989 ± 0.0922** |

*Detailed category error breakdown and 20 misclassified samples are documented in [`reports/category_analysis.md`](reports/category_analysis.md).*

### Out-of-Domain (Leave-One-Group-Out by Repo) Scores

When trained on 3 repositories and tested on a held-out 4th repository:
- `issue_type` Macro F1: `vscode` = 0.4828, `pandas` = 0.5385, `sklearn` = 0.3741
- `priority` Macro F1: `vscode` = 0.3939, `pandas` = 0.4776, `sklearn` = 0.4975
- `category` Macro F1: `react` = 0.1782, `vscode` = 0.1273, `pandas` = 0.1302, `sklearn` = 0.2067

---

## 🔬 Controlled Experiments

Full ablation tables and interpretations are in [`reports/experiments.md`](reports/experiments.md) and available under the **"Experiments"** tab in the UI:
1. **Model Comparison**: `LogisticRegression` and `LinearSVC` demonstrate comparable macro F1 on `issue_type` (~0.88-0.90), while `SGDClassifier` displays slightly higher fold variance.
2. **N-Gram Feature Range**: Unigrams `(1,1)` vs unigram+bigram `(1,2)` perform similarly; bigrams provide slight gains on `issue_type` by capturing phrases like "memory leak".
3. **Class Weighting**: `class_weight='balanced'` is critical to prevent classifiers from collapsing to majority classes (`medium` priority and `ui` category).

---

## 🚀 Quick Start (Local Setup)

### Prerequisites
- Python 3.10+
- Node.js 18+

### 1. Install Backend Dependencies & Fetch Data
```bash
pip install -r backend/requirements.txt
python scripts/fetch_data.py
```

### 2. Audit Labels & Train Pipeline
```bash
python scripts/audit_labels.py
python ml/train.py
python ml/evaluate.py
```

### 3. Start Backend Server
```bash
python -m uvicorn backend.main:app --port 8001 --reload
```

### 4. Start Frontend UI
```bash
cd frontend
npm install
npm run dev
```
Open [http://localhost:5173](http://localhost:5173) in your browser.

---

## ⚠️ Known Limitations

> These limitations are documented honestly. IssuePilot is a heuristic triage aid, not a ground-truth classifier.

| Limitation | Detail |
|---|---|
| **Category is unreliable** | Macro F1 ≈ 0.31 on held-out test data. Category labels are derived from keyword rules and are highly ambiguous (e.g. `ui` vs `performance` for rendering-slow issues). Do not rely on category predictions for automated workflows. |
| **Priority is dominated by "medium"** | 89.4% of training issues are labelled `medium` (reflecting typical GitHub label usage). Even with `class_weight='balanced'`, high confidence on `medium` mostly reflects majority-class prevalence, not a meaningful signal. |
| **Confidence scores are not calibrated probabilities** | LogisticRegression and SGDClassifier output estimated probabilities, but these are not post-hoc calibrated. LinearSVC confidence is computed via softmax of decision-function scores and is even less reliable as a probability. A "90% confidence" output does not mean the prediction is correct 90% of the time. |
| **Heuristic thresholds** | The thresholds used in the UI are heuristic choices, not tuned values derived from validation data: low-confidence warning at < 0.50, similar-issue filter at ≥ 0.30 similarity, "Likely duplicate" flag at ≥ 0.50 similarity. |
| **Out-of-domain generalisation is poor** | When held out by repository, `issue_type` Macro F1 drops to 0.37–0.54 and `category` to 0.13–0.21. The model has limited ability to generalise to repositories not seen during training. |

---

## 🐳 Running with Docker

```bash
docker-compose up --build
```
- Backend API: [http://localhost:8000](http://localhost:8000)
- Frontend UI: [http://localhost:3000](http://localhost:3000)
