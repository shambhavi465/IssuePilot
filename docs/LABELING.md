# IssuePilot — Heuristic Label Documentation & Source Lineage
> [!IMPORTANT]
> All labels in this dataset are **heuristic labels** derived from GitHub repository labels and keyword rules, NOT human ground truth.

## 1. Title Prefix Leakage Audit
Prefixes such as `BUG:`, `[BUG]`, `ENH:`, `[DOCS]` in issue titles can leak label identity to TF-IDF vectorizers.

### Prefix Prevalence by Repository

| Repository | Issues Total | Has Title Prefix | Prefix % |
|---|---|---|---|
| `facebook/react` | 200.0 | 104.0 | 52.0% |
| `microsoft/vscode` | 388.0 | 30.0 | 7.7% |
| `pandas-dev/pandas` | 58.0 | 45.0 | 77.6% |
| `scikit-learn/scikit-learn` | 181.0 | 43.0 | 23.8% |

---

## 2. Task: `issue_type` Label Lineage

**Fallback Rule**: Rows without matching label keywords default to None (dropped).

### Source Breakdown Count

| Class | label_exact | keyword_rule | Total |
|---||---|---|---|
| `bug` | 129 | 44 | **173** |
| `documentation` | 37 | 0 | **37** |
| `feature` | 5 | 22 | **27** |
| `question` | 0 | 8 | **8** |

### Keyword Mapping Rules

| Class | Keywords / Patterns |
|---|---|
| `bug` | `bug`, `type: bug`, `kind/bug`, `type:bug`, `defect`, `regression`, `crash`, `incorrect behavior` (+1 more) |
| `feature` | `enhancement`, `feature`, `feature request`, `new feature`, `kind/feature`, `type: enhancement`, `type:enhancement`, `improvement` (+1 more) |
| `documentation` | `documentation`, `docs`, `doc`, `readme`, `type: docs`, `type:docs`, `wiki`, `docstring` |
| `question` | `question`, `support`, `help wanted`, `type: question`, `type:question`, `discussion`, `needs info`, `need more info` (+3 more) |

---

## 2. Task: `priority` Label Lineage

**Fallback Rule**: Rows without matching label keywords default to 'medium'.

### Source Breakdown Count

| Class | label_exact | keyword_rule | default | Total |
|---||---|---|---|---|
| `high` | 3 | 22 | 0 | **25** |
| `low` | 1 | 0 | 0 | **1** |
| `medium` | 0 | 0 | 219 | **219** |

### Keyword Mapping Rules

| Class | Keywords / Patterns |
|---|---|
| `high` | `critical`, `urgent`, `p0`, `p1`, `regression`, `crash`, `blocker`, `severity: critical` (+5 more) |
| `low` | `minor`, `good first issue`, `p3`, `p4`, `trivial`, `priority: low`, `low priority`, `nice to have` (+1 more) |

---

## 2. Task: `category` Label Lineage

**Fallback Rule**: Rows without matching label keywords default to 'other'.

### Source Breakdown Count

| Class | label_exact | keyword_rule | default | Total |
|---||---|---|---|---|
| `api` | 0 | 26 | 0 | **26** |
| `build` | 1 | 50 | 0 | **51** |
| `other` | 0 | 0 | 3 | **3** |
| `performance` | 1 | 13 | 0 | **14** |
| `ui` | 3 | 148 | 0 | **151** |

### Keyword Mapping Rules

| Class | Keywords / Patterns |
|---|---|
| `ui` | `ui`, `ux`, `user interface`, `frontend`, `css`, `style`, `layout`, `visual` (+4 more) |
| `performance` | `performance`, `speed`, `slow`, `fast`, `memory`, `cpu`, `timeout`, `optimize` (+4 more) |
| `build` | `build`, `ci`, `cd`, `pipeline`, `deploy`, `install`, `setup`, `config` (+7 more) |
| `api` | `api`, `endpoint`, `rest`, `graphql`, `request`, `response`, `http`, `webhook` (+3 more) |
| `security` | `security`, `vulnerability`, `auth`, `authentication`, `token`, `csrf`, `xss`, `injection` (+3 more) |

---

## 3. Key Limitations & Weak-Label Assumptions

1. **Priority Default Imbalance**: ~90% of issues in open-source repositories do not possess explicit priority labels (`p0`, `critical`, etc.), causing priority labels to default to `medium`.
2. **Category Text Fallback Leakage**: When no category GitHub label exists, category rules scan the issue title and body for keywords (`ui`, `api`, `performance`, `security`, `build`). This means the label rule uses text signals, which overlaps with model inputs.
3. **Single Label per Issue**: GitHub issues can have multiple tags, but IssuePilot assigns a single deterministic class per task.
