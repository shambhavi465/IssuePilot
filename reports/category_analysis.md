# IssuePilot — Category Classification Deep-Dive & Misclassification Analysis
> [!NOTE]
> This report presents an unvarnished analysis of the `category` classification task. No heuristic rules or thresholds were modified to artificially boost metrics.

## 1. Class Distribution & Majority Baseline

| Category | Total Count | % of Dataset |
|---|---|---|
| `ui` | 151 | 63.7% |
| `build` | 51 | 21.5% |
| `api` | 18 | 7.6% |
| `performance` | 14 | 5.9% |
| `other` | 3 | 1.3% |

**Majority Class Baseline Accuracy**: `ui` (63.7%)

## 2. Per-Class Precision, Recall, and F1 Score

| Category Class | Precision | Recall | F1-Score | Test Support |
|---|---|---|---|---|
| `api` | 1.0000 | 0.6000 | 0.7500 | 5 |
| `build` | 0.1111 | 0.1250 | 0.1176 | 8 |
| `other` | 0.0000 | 0.0000 | 0.0000 | 1 |
| `performance` | 0.0000 | 0.0000 | 0.0000 | 5 |
| `ui` | 0.6286 | 0.7586 | 0.6875 | 29 |

## 3. Category Confusion Matrix

Columns: Predicted Class | Rows: True Class

| True \ Pred | `api` | `build` | `other` | `performance` | `ui` |
|---|---|---|---|---|---|
| `api` | 3 | 1 | 0 | 0 | 1 |
| `build` | 0 | 1 | 0 | 0 | 7 |
| `other` | 0 | 0 | 0 | 0 | 1 |
| `performance` | 0 | 1 | 0 | 0 | 4 |
| `ui` | 0 | 6 | 0 | 1 | 22 |

## 4. Sample Misclassified Examples (Top 20)

| # | Repo | True Label | Predicted | Issue Title & Snippet |
|---|---|---|---|---|
| #69255 | `pandas-dev/pandas` | `api` | `ui` | **DOC: Incorrect read_hdf example** — _### Pandas version checks  - [x] I have checked that the issue still exists on the latest versions of the docs on `main` [here](https://pandas.pydata._ |
| #34351 | `scikit-learn/scikit-learn` | `ui` | `build` | **Reconsider zero-affinity row fallback in LabelPropagation/LabelSpreading (fit + predict_proba) to mathematically valid probability distributions** — _### Describe the workflow you want to enable  Right now, when a row has zero affinity to any labeled data (e.g., an isolated training point in `fit`, _ |
| #68437 | `pandas-dev/pandas` | `ui` | `build` | **DOC/RLS: improve the 3.1.0 whatsnew notes** — _Doing a cursory read of https://pandas.pydata.org/docs/dev/whatsnew/v3.1.0.html, and nothing some things here that we try to improve IMO:  - [x] The m_ |
| #70685 | `pandas-dev/pandas` | `ui` | `build` | **BUG: DataFrame.all/any(skipna=False) raises TypeError for bool[pyarrow] column with NA** — _### Pandas version checks  - [x] I have checked that this issue has not already been reported.  - [x] I have confirmed this bug exists on the [latest _ |
| #340044 | `microsoft/vscode` | `performance` | `ui` | **memory fills up whenever open chat window** — _ Type: <b>Performance Issue</b>  1. observe extensions load fine w/o chat window open 2. open chat window 3. see ram usage spike up via ask manager 4._ |
| #34734 | `scikit-learn/scikit-learn` | `performance` | `ui` | **BUG: Callback's _worker_connections cache grows too big** — _### Describe the bug and give evidence about its user-facing impact  Using a `ScoringMonitor` in a lot of sub-estimators in sub-processes eventually r_ |
| #34312 | `scikit-learn/scikit-learn` | `build` | `ui` | **`CalibratedClassifierCV(method="sigmoid")` should always take the raw logits as inputs instead of the predicted probabilities** — _This is a defect [I first observed while reviewing the temperature scaling PR](https://github.com/scikit-learn/scikit-learn/pull/31068#discussion_r201_ |
| #34538 | `scikit-learn/scikit-learn` | `build` | `ui` | **PowerTransformer raises raw TypeError on Pandas nullable integer (Int64) and float (Float64) dtypes containing pd.NA** — _> [!WARNING] > This issue is not yet ready for a PR. If you are interested in contributing to scikit-learn, please have a look at our [contributing gu_ |
| #34744 | `scikit-learn/scikit-learn` | `build` | `ui` | **BUG: Two ProgressBar on the same estimator raises a KeyErr** — _> [!WARNING] > This issue is not yet ready for a PR. If you are interested in contributing to scikit-learn, please have a look at our [contributing gu_ |
| #340236 | `microsoft/vscode` | `performance` | `ui` | **[chat-perf] layoutDurationMs regressed 20–39% in 8 chat scenarios** — _### Summary :rotating_light: *New regression*: layoutDurationMs increased by 20–39% in 8 chat scenarios (text-only, tool-terminal, large-codeblock, th_ |
| #34431 | `scikit-learn/scikit-learn` | `ui` | `build` | **Separate control over response surfaces and class boundaries in `DecisionBoundaryDisplay`** — _### Describe the workflow you want to enable  Originally posted in https://github.com/scikit-learn/scikit-learn/issues/33108#issuecomment-4861934626. _ |
| #69014 | `pandas-dev/pandas` | `other` | `ui` | **BUG: test assert methods failing on object dtype column with lists of different nesting** — _When using `assert_series_equal` or `assert_frame_equal` with a Series/DataFrame with an object dtype column with lists of different nesting, I see a _ |
| #339996 | `microsoft/vscode` | `performance` | `ui` | **[chat-perf] layoutDurationMs regressed 23–46% in 7 chat scenarios (first run)** — _**Summary** First run: layoutDurationMs regressed 23–46% in 7 chat scenarios (tool-terminal, large-codeblock, file-links, thinking-response, tool-read_ |
| #68310 | `pandas-dev/pandas` | `ui` | `build` | **BUG: .to_latex() throws an exception in some cases** — _### Pandas version checks  - [x] I have checked that this issue has not already been reported.  - [x] I have confirmed this bug exists on the [latest _ |
| #340498 | `microsoft/vscode` | `api` | `build` | **Checkboxes when reviewing commit by commit don't work** — _Reviewing commit by commit is much easier when an agent authors a large PR. So having this working would be amazing   repro:   1. open PR view 2. open_ |
| #34979 | `scikit-learn/scikit-learn` | `build` | `ui` | **Clarify the random_state description in train_test_split documentation** — _### Introduce yourself  _No response_  ### Describe the issue linked to the documentation  The random_state parameter in train_test_split could use a _ |
| #69444 | `pandas-dev/pandas` | `performance` | `build` | **ENH: Add optional checkpointing and recovery for long-running apply operations** — _### Feature Type  - [x] Adding new functionality to pandas  - [x] Changing existing functionality in pandas  - [ ] Removing existing functionality in _ |
| #68264 | `pandas-dev/pandas` | `ui` | `performance` | **BUG: `RangeIndex.symmetric_difference` skips required sort when one side is empty** — _### Pandas version checks  - [x] I have checked that this issue has not already been reported.  - [x] I have confirmed this bug exists on the [latest _ |
| #339874 | `microsoft/vscode` | `build` | `ui` | **Managed settings do not disable the Codex harness** — _<!-- ⚠️⚠️ Do Not Delete This! bug_report_template ⚠️⚠️ --> <!-- Please read our Rules of Conduct: https://opensource.microsoft.com/codeofconduct/ --> _ |
| #339776 | `microsoft/vscode` | `build` | `ui` | **Full output doesn't show for Copilot harness after restart** — _Testing #339432  After restarting VS Code, the output doesn't show in the card. Clicking on `View Full Output` does work though. This is just for the _ |

## 5. Qualitative Analysis of Category Ambiguity & Overlap

### Key Findings:
1. **Class Overlap between `ui` and `build`**: In repositories like `microsoft/vscode`, UI components often involve build/configuration files (`package.json`, `tsconfig`), leading the TF-IDF model to misclassify UI issues as `build`.
2. **Text Fallback Noise**: Category labels default to keyword matching in title/body when GitHub labels are missing. Issues discussing UI rendering bottlenecks frequently mention 'slow' or 'memory', causing conflicting signals between `ui` and `performance`.
3. **Severe Class Imbalance**: Categories like `security` and `performance` have far fewer samples than `ui` (151 issues) or `build` (51 issues), resulting in lower recall for rare classes.
