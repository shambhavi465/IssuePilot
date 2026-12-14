"""
Train TF-IDF + linear classifiers for GitHub issue triage.

Handles:
  - Prefix stripping vs raw title text evaluation (Item 1)
  - Majority-class baseline accuracy reporting (Item 1)
  - Training best model per task with strip_prefixes=True as default
  - Saving artifacts to models/
"""
import json
import sys
import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression, SGDClassifier
from sklearn.svm import LinearSVC
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    classification_report,
    confusion_matrix,
)
import joblib

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from ml.labeling import apply_labels
from ml.preprocess import clean_text

DATA_CSV = ROOT / "data" / "issues.csv"
MODELS_DIR = ROOT / "models"
MIN_CLASS_SAMPLES = 10

TASKS = ["issue_type", "priority", "category"]


def get_models():
    """Return a fresh dict of unfitted models for one training run."""
    return {
        "LogisticRegression": LogisticRegression(
            max_iter=1000,
            class_weight="balanced",
            random_state=42,
            n_jobs=-1,
        ),
        "LinearSVC": LinearSVC(
            max_iter=2000,
            class_weight="balanced",
            random_state=42,
        ),
        "SGDClassifier": SGDClassifier(
            loss="log_loss",
            max_iter=1000,
            class_weight="balanced",
            random_state=42,
            n_jobs=-1,
        ),
    }


def merge_small_classes(series: pd.Series, min_samples: int, merge_into: str) -> pd.Series:
    """Replace classes with < min_samples examples with merge_into label."""
    counts = series.value_counts()
    small = counts[counts < min_samples].index.tolist()
    if small:
        print(f"    Merging small classes {small} -> '{merge_into}'")
        series = series.replace({c: merge_into for c in small})
    return series


def drop_small_classes(df: pd.DataFrame, col: str, min_samples: int) -> pd.DataFrame:
    """Drop rows belonging to classes with < min_samples examples."""
    counts = df[col].value_counts()
    small = counts[counts < min_samples].index.tolist()
    if small:
        print(f"    Dropping rows with small {col} classes: {small}")
        df = df[~df[col].isin(small)]
    return df


def main():
    MODELS_DIR.mkdir(exist_ok=True)

    print(f"Loading {DATA_CSV} ...")
    df = pd.read_csv(DATA_CSV)
    df["title"] = df["title"].fillna("")
    df["body"] = df["body"].fillna("")

    df = apply_labels(df)

    # Prune small classes
    df = drop_small_classes(df, "issue_type", MIN_CLASS_SAMPLES)
    df["priority"] = merge_small_classes(df["priority"], MIN_CLASS_SAMPLES, "medium")
    df["category"] = merge_small_classes(df["category"], MIN_CLASS_SAMPLES, "other")

    print(f"\nFinal dataset size: {len(df)} rows")

    # Majority class baseline
    print("\n=== Class distributions & Majority-Class Baselines ===")
    majority_baselines = {}
    for task in TASKS:
        counts = df[task].value_counts()
        maj_class = counts.index[0]
        maj_acc = counts.iloc[0] / len(df)
        majority_baselines[task] = {
            "majority_class": str(maj_class),
            "baseline_accuracy": round(float(maj_acc), 4),
        }
        print(f"\n{task}:")
        print(counts.to_string())
        print(f"  -> Majority class: '{maj_class}' (Baseline Accuracy: {maj_acc:.2%})")

    # Save issue metadata
    meta_cols = ["number", "title", "repo", "url", "issue_type", "priority", "category"]
    available_cols = [c for c in meta_cols if c in df.columns]
    df_meta = df[available_cols].reset_index(drop=True)
    df_meta.to_csv(MODELS_DIR / "issue_meta.csv", index=False)

    # Compare metrics WITH vs WITHOUT title prefix stripping
    text_stripped = df.apply(lambda r: clean_text(r["title"], r["body"], strip_prefixes=True), axis=1).values
    text_raw = df.apply(lambda r: clean_text(r["title"], r["body"], strip_prefixes=False), axis=1).values

    indices = np.arange(len(df))
    train_idx, test_idx = train_test_split(
        indices, test_size=0.2, random_state=42, stratify=df["issue_type"].values
    )

    print("\n" + "=" * 60)
    print("ITEM 1: PREFIX LEAKAGE COMPARISON (WITH vs WITHOUT STRIPPING)")
    print("=" * 60)

    comparison_results = {}

    for mode_name, X_text in [("stripped_default", text_stripped), ("raw_unstripped", text_raw)]:
        print(f"\n---> Mode: {mode_name}")
        vec = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, min_df=2, max_features=50_000)
        X_train = vec.fit_transform(X_text[train_idx])
        X_test = vec.transform(X_text[test_idx])

        mode_metrics = {}
        for task in TASKS:
            y_train = df[task].values[train_idx]
            y_test = df[task].values[test_idx]

            clf = LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42)
            clf.fit(X_train, y_train)
            preds = clf.predict(X_test)
            acc = accuracy_score(y_test, preds)
            f1 = f1_score(y_test, preds, average="macro", zero_division=0)
            mode_metrics[task] = {"accuracy": round(float(acc), 4), "macro_f1": round(float(f1), 4)}
            print(f"  {task:<12} (LogisticRegression): acc={acc:.4f}, macro_f1={f1:.4f}")

        comparison_results[mode_name] = mode_metrics

    # Now fit & save standard default models (using strip_prefixes=True)
    print("\nFitting final vectorizer and best models with strip_prefixes=True ...")
    vec_final = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, min_df=2, max_features=50_000)
    X_train_final = vec_final.fit_transform(text_stripped[train_idx])
    X_test_final = vec_final.transform(text_stripped[test_idx])
    X_full = vec_final.transform(text_stripped)

    joblib.dump(vec_final, MODELS_DIR / "vectorizer.joblib")
    joblib.dump(X_full, MODELS_DIR / "tfidf_matrix.joblib")

    all_metrics = {
        "prefix_leakage_comparison": comparison_results,
        "majority_baselines": majority_baselines,
    }

    for task in TASKS:
        print(f"\nTask: {task}")
        y_train = df[task].values[train_idx]
        y_test = df[task].values[test_idx]
        classes = sorted(df[task].unique().tolist())

        task_metrics = {}
        best_f1 = -1.0
        best_model_name = None
        best_model = None
        best_cm = None

        for model_name, model in get_models().items():
            model.fit(X_train_final, y_train)
            y_pred = model.predict(X_test_final)
            acc = accuracy_score(y_test, y_pred)
            f1 = f1_score(y_test, y_pred, average="macro", zero_division=0)
            cm = confusion_matrix(y_test, y_pred, labels=classes).tolist()

            task_metrics[model_name] = {
                "accuracy": round(float(acc), 4),
                "macro_f1": round(float(f1), 4),
            }

            if f1 > best_f1:
                best_f1 = f1
                best_model_name = model_name
                best_model = model
                best_cm = cm

        print(f"  Best model for {task}: {best_model_name} (macro_f1={best_f1:.4f})")
        joblib.dump(best_model, MODELS_DIR / f"model_{task}.joblib")

        all_metrics[task] = {
            "models": task_metrics,
            "best_model": best_model_name,
            "classes": classes,
            "confusion_matrix": best_cm,
        }

    with open(MODELS_DIR / "metrics.json", "w") as f:
        json.dump(all_metrics, f, indent=2)

    print("\nSaved metrics.json and all artifacts to models/")


if __name__ == "__main__":
    main()
