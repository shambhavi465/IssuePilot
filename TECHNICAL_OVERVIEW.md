# IssuePilot Project Notes

## 1. Project purpose
IssuePilot is an explainable ML-based GitHub issue triage tool. It takes a GitHub issue title and body, predicts:
- issue type (`bug`, `feature`, `documentation`, `question`)
- priority (`high`, `medium`, `low`)
- category (`ui`, `performance`, `build`, `api`, `security`, etc.)
- similar historical issues that may be duplicates

It also shows word-level explanations for predictions using TF-IDF + linear model coefficients, so the user can understand why a label was chosen.

---

## 2. High-level architecture

The project is split into 3 main layers:

1. Data + ML pipeline (Python)
2. API layer (FastAPI)
3. UI layer (React + Vite)

The overall runtime flow is:

`Issue text -> preprocessing -> TF-IDF vectorizer -> trained linear classifiers -> predictions + explanations -> API -> frontend UI`

This is the high-level flow used by the app:

```text
Frontend (React)
       |
       | POST /predict
       v
FastAPI backend
       |
       | load artifacts at startup
       v
ML inference pipeline
       |
       | clean_text(title, body)
       | -> TF-IDF transform
       | -> logistic/linear models
       | -> top prediction + explanation
       + -> cosine similarity against historical issue vectors
       v
API response with issue_type / priority / category / similar_issues
```

---

## 3. Tech stack

### Backend / ML
- Python 3.10+
- FastAPI
- Uvicorn
- scikit-learn
- Pandas
- NumPy
- Joblib
- Requests

### Frontend
- React 19
- Vite
- Recharts
- CSS/Tailwind-style styling

### Data & project tooling
- GitHub REST API for issue collection
- CSV datasets in `data/`
- Docker Compose for containerized local run

### Primary dependency files
- [backend/requirements.txt](backend/requirements.txt)
- [frontend/package.json](frontend/package.json)
- [docker-compose.yml](docker-compose.yml)

---

## 4. Folder structure

```text
issuepilot/
├── backend/
│   ├── main.py              # FastAPI app and endpoints
│   └── requirements.txt    # backend dependencies
├── data/
│   ├── issues.csv           # fetched raw issue dataset
│   └── sample_issues.csv    # fallback sample dataset
├── docs/
│   └── LABELING.md          # label lineage and heuristic rule docs
├── frontend/
│   ├── src/
│   ├── package.json
│   └── README.md
├── ml/
│   ├── labeling.py          # label assignment heuristics
│   ├── preprocess.py        # text cleaning + title prefix stripping
│   ├── predict.py           # artifact loading and inference
│   ├── train.py             # training pipeline
│   └── evaluate.py          # evaluation and experiment report generation
├── models/
│   ├── vectorizer.joblib
│   ├── model_issue_type.joblib
│   ├── model_priority.joblib
│   ├── model_category.joblib
│   ├── metrics.json
│   ├── experiments.json
│   └── issue_meta.csv
├── notebooks/
│   └── exploration.ipynb
├── reports/
│   ├── category_analysis.md
│   └── experiments.md
├── scripts/
│   ├── fetch_data.py        # fetch issue dataset from GitHub / fallback sources
│   ├── audit_labels.py      # checks label leakage and audit quality
│   ├── generate_sample.py   # generate sample test data
│   ├── test_api.py          # API smoke/test script
│   └── ...
├── tests/
│   └── test_predict_contract.py
├── README.md
├── PROJECT_NOTES.md
└── docker-compose.yml
```

---

## 5. Core flow: how everything happens

### Step 1: Data collection
File: [scripts/fetch_data.py](scripts/fetch_data.py)

This script tries to gather issue data from:
1. GitHub REST API for public repositories
2. Hugging Face dataset fallback
3. bundled sample CSV fallback

The target repositories are:
- `pandas-dev/pandas`
- `scikit-learn/scikit-learn`
- `facebook/react`
- `microsoft/vscode`

It saves the final dataset to `data/issues.csv`.

Important implementation details:
- Pull requests are filtered out
- Only public issue objects are included
- issue metadata stored: number, title, body, labels, repo, url, created_at
- rate-limited API responses are handled gracefully

---

### Step 2: Labeling logic
Files: [ml/labeling.py](ml/labeling.py), [docs/LABELING.md](docs/LABELING.md)

The labels are not human-annotated ground truth. They are derived from GitHub labels and keyword rules.

The script `apply_labels(df)` creates three target columns:
- `issue_type`
- `priority`
- `category`

It works like this:
- parse the raw `labels` field into a list
- match known keywords like `bug`, `feature`, `performance`, `critical`, etc.
- if nothing matches, a default is applied

Examples from code:
- `issue_type` default: drop rows with no type label
- `priority` default: `medium`
- `category` default: `other`

This means the system is a heuristic triage model, not a gold-standard issue taxonomy.

---

### Step 3: Text cleaning and preprocessing
File: [ml/preprocess.py](ml/preprocess.py)

Before training or inference, the issue title and body are merged and cleaned.

The cleaning pipeline includes:
- stripping title prefixes like `[BUG]`, `BUG:`, `ENH:`, etc. when `strip_prefixes=True`
- trimming long bodies to a max length
- removing fenced code blocks
- removing inline code
- removing URLs and HTML tags
- stripping markdown symbols like `#`, `*`, `_`, `>`, etc.
- lower-casing and whitespace normalization

This matters because prefixes like `BUG:` can leak label information to the model and artificially inflate accuracy.

---

### Step 4: Model training
File: [ml/train.py](ml/train.py)

This is the central training script.

It performs:
- load cleaned issue dataset
- apply heuristic labels
- prune rare classes
- compute majority-class baselines
- fit TF-IDF vectorizer on cleaned text
- train multiple classifiers for each task
- compare model performance
- save best model per task as joblib files
- save metrics and metadata to the `models/` folder

The tasks are:
- `issue_type`
- `priority`
- `category`

The model candidates are:
- `LogisticRegression`
- `LinearSVC`
- `SGDClassifier`

The vectorizer is set to:
- `TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, min_df=2, max_features=50_000)`

This means both unigram and bigram features are used, which helps capture phrases like `memory leak` or `render crash`.

The model artifacts saved are:
- `vectorizer.joblib`
- `model_issue_type.joblib`
- `model_priority.joblib`
- `model_category.joblib`
- `tfidf_matrix.joblib`
- `issue_meta.csv`
- `metrics.json`

---

### Step 5: Evaluation and experiments
Files: [ml/evaluate.py](ml/evaluate.py), [README.md](README.md), [reports/experiments.md](reports/experiments.md)

The project does more than just train a model. It also evaluates rigorously:

1. Train/test split evaluation
2. 5-fold stratified cross-validation
3. leave-one-repository-out generalization checks
4. ablation experiments
5. misclassification analysis for category prediction

Important evaluation findings documented in the project:
- `issue_type` is the strongest task
- `priority` is easier because majority issue labels default to `medium`
- `category` is relatively weak and noisy because category labels are harder to infer from issue text
- title prefix stripping is important to avoid label leakage

The project explicitly warns that the labels are heuristic and not perfect ground truth.

---

### Step 6: Inference and explanations
File: [ml/predict.py](ml/predict.py)

This is the runtime prediction engine.

It loads the saved artifacts once using `load_artifacts()` at backend startup:
- vectorizer
- 3 models
- full TF-IDF training matrix
- issue metadata for duplicates

The main method is `predict_all(title, body)`.

It does:
- clean the text from input title + body
- transform text with the pre-trained TF-IDF vectorizer
- for each task (`issue_type`, `priority`, `category`):
  - get top 2 predicted labels and confidences
  - compute the explanation terms using the model coefficient weights
  - filter stopwords and low-weight terms
- run cosine similarity against historical training issues to find top similar issues

For similarity matching:
- it computes cosine similarity between the new text vector and all indexed TF-IDF vectors
- returns the strongest matches above a threshold
- marks matches with similarity >= 0.50 as likely duplicates

The code also generates a “why this prediction?” explanation by using the product:

`TF-IDF term value × model coefficient for the predicted class`

Only positive contributions are kept, which makes the explanation more interpretable.

---

### Step 7: FastAPI backend
File: [backend/main.py](backend/main.py)

The backend exposes endpoints:

- `GET /health` -> health check
- `POST /predict` -> returns prediction + explanation + similar issues
- `GET /metrics` -> metrics JSON from `models/metrics.json`
- `GET /experiments` -> experiment data from `models/experiments.json`

The app uses a lifespan hook to load model artifacts on startup.

Data models are defined with Pydantic:
- `IssueRequest`
- `TaskPrediction`
- `SimilarIssue`
- `PredictResponse`

This means the backend is the central access layer between the model and UI.

---

### Step 8: Frontend user flow
Files:
- [frontend/src/App.jsx](frontend/src/App.jsx)
- [frontend/src/pages/TriagePage.jsx](frontend/src/pages/TriagePage.jsx)
- [frontend/src/pages/MetricsPage.jsx](frontend/src/pages/MetricsPage.jsx)
- [frontend/src/pages/ExperimentsPage.jsx](frontend/src/pages/ExperimentsPage.jsx)

The React app has 3 tabs:
- Triage
- Metrics
- Experiments

#### Triage page flow
Users enter:
- Issue title
- Issue body

On submit:
- `fetch(`${apiUrl}/predict`)`
- backend returns predictions and similar issues
- UI renders 3 prediction cards:
  - Type
  - Priority
  - Category
- Similar issues are displayed in a table

The page also includes sample issue buttons to quickly test the model.

#### Metrics page
It fetches `GET /metrics` and shows model comparison charts and confusion matrices.

#### Experiments page
It fetches `GET /experiments` and renders ablation charts for:
- model comparison
- n-gram range comparison
- class-weight comparison

---

## 6. Important project design decisions and caveats

### A. Heuristic labels, not human-annotated labels
The project is very explicit that the labels are generated by rule-based heuristics from GitHub labels and keywords. This means the training data is useful for exploration, but not ground truth data.

### B. Prefix leakage awareness
The training pipeline intentionally strips issue title prefixes like `[BUG]` or `BUG:` to prevent the model from learning label names directly from the title.

### C. Category prediction is weak
The project documents that category predictions are much less reliable than issue type or priority predictions. This is a major caveat to keep in mind in production use.

### D. Similar issue detection is heuristic
Duplicate detection is based on cosine similarity over TF-IDF vectors, not on a semantic embedding model or exact duplicate matching.

### E. Confidence is not calibrated probability
The system reports model probability-like confidence values, but those should not be treated as statistically calibrated probabilities.

---

## 7. Local runtime flow

### Option 1: Local Python + Node run
From the project root:

```bash
pip install -r backend/requirements.txt
python scripts/fetch_data.py
python scripts/audit_labels.py
python ml/train.py
python ml/evaluate.py
python -m uvicorn backend.main:app --port 8001 --reload
```

Then start frontend:

```bash
cd frontend
npm install
npm run dev
```

Open:
- backend at `http://localhost:8001`
- frontend at `http://localhost:5173`

### Option 2: Docker Compose
File: [docker-compose.yml](docker-compose.yml)

```bash
docker-compose up --build
```

This starts:
- backend on port `8000`
- frontend on port `3000`

---

## 8. Most important files to understand first
If you want to understand the project quickly, read in this order:
1. [README.md](README.md)
2. [backend/main.py](backend/main.py)
3. [ml/train.py](ml/train.py)
4. [ml/predict.py](ml/predict.py)
5. [ml/preprocess.py](ml/preprocess.py)
6. [ml/labeling.py](ml/labeling.py)
7. [frontend/src/pages/TriagePage.jsx](frontend/src/pages/TriagePage.jsx)
8. [docs/LABELING.md](docs/LABELING.md)

---

## 9. Summary
IssuePilot is a clean example of a small end-to-end ML product:
- data gathering from GitHub issue APIs
- heuristic labeling from issue metadata
- TF-IDF preprocessing
- trained linear classifiers for triage tasks
- FastAPI inference service
- React dashboard for demo and exploration
- evaluation with metrics and ablation experimentation

The core idea is not just classification; it is explainable automated issue triage with confidence, evidence, and duplicate detection in one workflow.
