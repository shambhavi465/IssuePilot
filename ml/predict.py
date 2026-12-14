"""
Inference module: load trained models and make predictions.

Functions exposed to the FastAPI backend:
  load_artifacts()   - call once at startup
  predict_all(title, body) -> dict  - per-task predictions with explanations
  find_similar(title, body, top_n)  - cosine-similar issues
"""
import numpy as np
import pandas as pd
import joblib
from pathlib import Path
from sklearn.metrics.pairwise import cosine_similarity
import sys

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
from ml.preprocess import clean_text

MODELS_DIR = ROOT / "models"
TASKS = ["issue_type", "priority", "category"]

# Module-level singletons (loaded once at startup)
_vectorizer = None
_models: dict = {}
_tfidf_matrix = None
_issue_meta: pd.DataFrame = None

# ---------------------------------------------------------------------------
# English stopwords to filter from explanations.
# We keep negations that genuinely affect sentiment / issue meaning.
# ---------------------------------------------------------------------------
_EXPLANATION_STOPWORDS = {
    "i", "me", "my", "myself", "we", "our", "ours", "ourselves", "you", "your",
    "yours", "yourself", "yourselves", "he", "him", "his", "himself", "she",
    "her", "hers", "herself", "it", "its", "itself", "they", "them", "their",
    "theirs", "themselves", "what", "which", "who", "whom", "this", "that",
    "these", "those", "am", "is", "are", "was", "were", "be", "been", "being",
    "have", "has", "had", "having", "do", "does", "did", "doing", "a", "an",
    "the", "and", "but", "if", "or", "because", "as", "until", "while", "of",
    "at", "by", "for", "with", "about", "against", "between", "into",
    "through", "during", "before", "after", "above", "below", "to", "from",
    "up", "down", "in", "out", "on", "off", "over", "under", "again",
    "further", "then", "once", "here", "there", "when", "where", "why", "how",
    "all", "both", "each", "few", "more", "most", "other", "some", "such",
    "only", "own", "same", "so", "than", "too", "very", "s", "t", "can",
    "will", "just", "should", "now", "d", "ll", "m", "o", "re", "ve", "y",
    "ain", "ma", "its", "also", "just", "any", "also", "would", "could",
    "may", "might", "shall", "need", "ought", "must", "used", "using",
    "get", "got", "one", "two", "three", "new", "make", "made", "way", "see",
}
# Negations to KEEP even though they're common words
_KEEP_TERMS = {"not", "no", "cannot", "never", "nor", "neither", "without"}

_EXPLANATION_MIN_WEIGHT = 0.005


# ---------------------------------------------------------------------------
# Startup
# ---------------------------------------------------------------------------

def load_artifacts():
    """Load all joblib artifacts into module globals. Call once at startup."""
    global _vectorizer, _models, _tfidf_matrix, _issue_meta

    _vectorizer = joblib.load(MODELS_DIR / "vectorizer.joblib")
    for task in TASKS:
        _models[task] = joblib.load(MODELS_DIR / f"model_{task}.joblib")
    _tfidf_matrix = joblib.load(MODELS_DIR / "tfidf_matrix.joblib")
    _issue_meta = pd.read_csv(MODELS_DIR / "issue_meta.csv")
    print(f"Loaded artifacts: {len(_issue_meta)} issues in similarity index.")


# ---------------------------------------------------------------------------
# Confidence
# ---------------------------------------------------------------------------

def _get_top2_labels(model, vec) -> list:
    """
    Return the top-2 (label, confidence) pairs sorted by confidence desc.
    Works for models with predict_proba and LinearSVC (softmax of decision).
    """
    classes = list(model.classes_)

    if hasattr(model, "predict_proba"):
        probs = model.predict_proba(vec)[0]
    else:
        # LinearSVC: softmax of decision_function
        raw = model.decision_function(vec)[0]
        if isinstance(raw, float) or (hasattr(raw, "ndim") and raw.ndim == 0):
            p = 1.0 / (1.0 + np.exp(-float(raw)))
            probs = np.array([1.0 - p, p])
        else:
            raw = np.asarray(raw, dtype=float)
            raw -= raw.max()
            exp_s = np.exp(raw)
            probs = exp_s / exp_s.sum()

    sorted_idx = np.argsort(probs)[::-1]
    result = []
    for i in sorted_idx[:2]:
        result.append({
            "label": str(classes[i]),
            "confidence": round(float(probs[i]), 4),
        })
    return result


# ---------------------------------------------------------------------------
# Explanation
# ---------------------------------------------------------------------------

def _get_explanation(model, vec, predicted_class: str, classes: list, top_n: int = 5) -> list:
    """
    Explain prediction: weight = tfidf_value[term] × coef_[class][term].

    - Filters out English stopwords (but keeps negations like "not", "no", etc.)
    - Filters out terms with weight < _EXPLANATION_MIN_WEIGHT (0.005)
    - Returns fewer than top_n terms if not enough pass filters.
    - Returns [] if none pass – the caller / UI will show the "no strong terms" message.
    Works for LogisticRegression, LinearSVC, and SGDClassifier (all expose coef_).
    """
    if not hasattr(model, "coef_"):
        return []

    feature_names = np.array(_vectorizer.get_feature_names_out())
    class_idx = list(classes).index(predicted_class)

    # coef_ shape: (n_classes, n_features) for multiclass,
    #              (1, n_features) for binary LinearSVC / SGD
    if model.coef_.shape[0] == 1:
        coefs = model.coef_[0]
        if class_idx == 0:
            coefs = -coefs  # decision boundary flips for first class
    else:
        coefs = model.coef_[class_idx]

    # TF-IDF values for this input (sparse → dense)
    tfidf_vals = np.asarray(vec.todense()).flatten()

    # Weight = tfidf * coef; only positive contributions matter
    weights = tfidf_vals * coefs

    result = []
    for idx in np.argsort(weights)[::-1]:
        if weights[idx] <= 0 or tfidf_vals[idx] == 0:
            break

        term = str(feature_names[idx])
        weight = float(weights[idx])

        # Filter: skip stopwords (unless it's a keep-term like "not")
        if term.lower() in _EXPLANATION_STOPWORDS and term.lower() not in _KEEP_TERMS:
            continue

        # Filter: skip terms below minimum weight threshold
        if weight < _EXPLANATION_MIN_WEIGHT:
            continue

        result.append({
            "term": term,
            "weight": round(weight, 5),
        })
        if len(result) >= top_n:
            break

    return result


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def predict_all(title: str, body: str) -> dict:
    """
    Run type, priority, and category classifiers.
    Returns dict keyed by task with:
      - label        : top predicted label
      - confidence   : top confidence score
      - second_label : second-best label
      - second_conf  : second-best confidence
      - explanation  : filtered term list (or [] → UI shows fallback message)
    """
    text = clean_text(title, body)
    vec = _vectorizer.transform([text])

    results = {}
    for task in TASKS:
        model = _models[task]
        top2 = _get_top2_labels(model, vec)
        label = top2[0]["label"]
        confidence = top2[0]["confidence"]
        second_label = top2[1]["label"] if len(top2) > 1 else None
        second_conf = top2[1]["confidence"] if len(top2) > 1 else None

        classes = list(model.classes_)
        explanation = _get_explanation(model, vec, label, classes)

        results[task] = {
            "label": label,
            "confidence": confidence,
            "second_label": second_label,
            "second_conf": round(second_conf, 4) if second_conf is not None else None,
            "explanation": explanation,
        }

    results["similar_issues"] = find_similar(title, body, top_n=5)
    return results


def find_similar(title: str, body: str, top_n: int = 5) -> list:
    """
    Find the top_n most similar issues in the training set by cosine similarity
    on TF-IDF vectors. Only returns issues with similarity >= 0.30.
    Rows with similarity >= 0.50 are flagged as likely duplicates.
    """
    THRESHOLD = 0.30
    DUPLICATE_THRESHOLD = 0.50

    text = clean_text(title, body)
    vec = _vectorizer.transform([text])

    sims = cosine_similarity(vec, _tfidf_matrix).flatten()
    top_indices = np.argsort(sims)[::-1][:top_n * 3]  # fetch more, filter down

    similar = []
    for idx in top_indices:
        if idx >= len(_issue_meta):
            continue
        sim = float(sims[idx])
        if sim < THRESHOLD:
            break  # sorted desc, so rest will also be below threshold
        row = _issue_meta.iloc[idx]
        similar.append({
            "number":     int(row.get("number", 0)),
            "title":      str(row.get("title", "")),
            "repo":       str(row.get("repo", "")),
            "url":        str(row.get("url", "")),
            "similarity": round(sim, 4),
            "likely_duplicate": sim >= DUPLICATE_THRESHOLD,
        })
        if len(similar) >= top_n:
            break

    return similar
