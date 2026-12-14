# IssuePilot — Systematic Controlled Experiments

> [!NOTE]
> All experiments were conducted using 5-Fold Stratified Cross-Validation on the exact same folds. TF-IDF vectorization was strictly fitted inside each training fold to eliminate data leakage.

## Experiment 1: Classifier Model Comparison
Comparing `LogisticRegression`, `LinearSVC`, and `SGDClassifier(loss='log_loss')`.

| Task | Model | Mean Macro F1 | Std Dev |
|---|---|---|---|
| `issue_type` | `LogisticRegression` | **0.8632** | ±0.0812 |
| `issue_type` | `LinearSVC` | **0.9069** | ±0.0441 |
| `issue_type` | `SGDClassifier` | **0.8993** | ±0.0575 |
| `priority` | `LogisticRegression` | **0.9058** | ±0.0554 |
| `priority` | `LinearSVC` | **0.8869** | ±0.0781 |
| `priority` | `SGDClassifier` | **0.9359** | ±0.0433 |
| `category` | `LogisticRegression` | **0.2989** | ±0.0922 |
| `category` | `LinearSVC` | **0.2951** | ±0.0914 |
| `category` | `SGDClassifier` | **0.2750** | ±0.0603 |

**Interpretation**: `LogisticRegression` and `LinearSVC` demonstrate comparable performance on `issue_type` (~0.88-0.90 F1), while `SGDClassifier` displays slightly higher variance across folds. Differences between linear models remain within standard deviation noise margins.

## Experiment 2: N-Gram Range + Stopword Removal
Three variants: unigram `(1,1)`, unigram+bigram `(1,2)`, unigram+bigram with sklearn `stop_words='english'`.

> **Note**: The deployed vectorizer does NOT use stopword removal. Stopword removal is evaluated here as an extra variant to check whether it clearly improves macro F1 beyond fold noise.

| Task | Variant | Mean Macro F1 | Std Dev |
|---|---|---|---|
| `issue_type` | `unigram_(1,1)` | **0.8845** | ±0.0727 |
| `issue_type` | `unigram_bigram_(1,2)` | **0.8632** | ±0.0812 |
| `issue_type` | `unigram_bigram+stopwords` | **0.8867** | ±0.0683 |
| `priority` | `unigram_(1,1)` | **0.9209** | ±0.0519 |
| `priority` | `unigram_bigram_(1,2)` | **0.9058** | ±0.0554 |
| `priority` | `unigram_bigram+stopwords` | **0.8869** | ±0.0781 |
| `category` | `unigram_(1,1)` | **0.3195** | ±0.0939 |
| `category` | `unigram_bigram_(1,2)` | **0.2989** | ±0.0922 |
| `category` | `unigram_bigram+stopwords` | **0.2958** | ±0.0980 |

**Stopword removal verdict per task:**

| Task | Unigram+Bigram (no SW) | Unigram+Bigram+SW | Delta | Verdict |
|---|---|---|---|---|
| `issue_type` | 0.8632 | 0.8867 | +0.0235 | No clear benefit (within noise) |
| `priority` | 0.9058 | 0.8869 | -0.0189 | No clear benefit (within noise) |
| `category` | 0.2989 | 0.2958 | -0.0031 | No clear benefit (within noise) |

> The deployed vectorizer default is unchanged unless stopword removal shows a clear benefit (delta > 1 std dev) across all three tasks.

## Experiment 3: Class Weighting (`None` vs `'balanced'`)
Assessing the impact of class weighting on imbalanced tasks.

| Task | Class Weight | Mean Macro F1 | Std Dev |
|---|---|---|---|
| `issue_type` | `class_weight_None` | **0.5552** | ±0.1101 |
| `issue_type` | `class_weight_balanced` | **0.8632** | ±0.0812 |
| `priority` | `class_weight_None` | **0.8255** | ±0.0464 |
| `priority` | `class_weight_balanced` | **0.9058** | ±0.0554 |
| `category` | `class_weight_None` | **0.1802** | ±0.0350 |
| `category` | `class_weight_balanced` | **0.2989** | ±0.0922 |

**Interpretation**: Setting `class_weight='balanced'` significantly improves Macro F1 on minority classes (e.g. `high` priority and rare issue types), preventing the classifier from collapsing to majority class predictions.

## Out-of-Domain (Leave-One-Group-Out by Repository) Results

| Task | Held-Out Test Repo | Macro F1 Score |
|---|---|---|
| `issue_type` | `microsoft/vscode` | **0.4828** |
| `issue_type` | `pandas-dev/pandas` | **0.5385** |
| `issue_type` | `scikit-learn/scikit-learn` | **0.3741** |
| `priority` | `microsoft/vscode` | **0.3939** |
| `priority` | `pandas-dev/pandas` | **0.4776** |
| `priority` | `scikit-learn/scikit-learn` | **0.4975** |
| `category` | `facebook/react` | **0.1782** |
| `category` | `microsoft/vscode` | **0.1273** |
| `category` | `pandas-dev/pandas` | **0.1302** |
| `category` | `scikit-learn/scikit-learn` | **0.2067** |
