
import json
from pathlib import Path

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import f1_score, accuracy_score


ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "outputs" / "task4"

TRAIN_FILE = DATA_DIR / "train_contextual.jsonl"
DEV_FILE = DATA_DIR / "dev_contextual.jsonl"

OUTPUT_DIR = DATA_DIR / "tuned_baseline"

LABELS = [
    "ACTION_ITEM",
    "DEADLINE",
    "DECISION",
    "DOCUMENT_STATUS",
    "FACT",
    "LEGAL_INTERPRETATION",
    "LEGAL_REFERENCE",
    "OPEN_QUESTION",
    "OTHER",
    "RECOMMENDATION",
    "RISK",
    "SCHEDULED_EVENT"
]


def load_data(path):
    with path.open("r", encoding="utf-8") as file:
        return [
            json.loads(line)
            for line in file
            if line.strip()
        ]


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    train = load_data(TRAIN_FILE)
    dev = load_data(DEV_FILE)

    X_train = [row["context"] for row in train]
    y_train = [row["label"] for row in train]

    X_dev = [row["context"] for row in dev]
    y_dev = [row["label"] for row in dev]

    configurations = []

    for ngram_range in [(1, 1), (1, 2), (1, 3)]:
        for c_value in [0.1, 0.5, 1.0, 2.0, 5.0]:

            model = Pipeline([
                (
                    "tfidf",
                    TfidfVectorizer(
                        ngram_range=ngram_range,
                        sublinear_tf=True,
                        max_features=40000
                    )
                ),
                (
                    "classifier",
                    LogisticRegression(
                        C=c_value,
                        max_iter=2000,
                        class_weight="balanced",
                        random_state=42
                    )
                )
            ])

            model.fit(X_train, y_train)

            predictions = model.predict(X_dev)

            macro_f1 = f1_score(
                y_dev,
                predictions,
                labels=LABELS,
                average="macro",
                zero_division=0
            )

            accuracy = accuracy_score(y_dev, predictions)

            configurations.append({
                "ngram_range": list(ngram_range),
                "C": c_value,
                "macro_f1": float(macro_f1),
                "accuracy": float(accuracy)
            })

            print(
                "N-gram:", ngram_range,
                "| C:", c_value,
                "| Macro-F1:", round(macro_f1, 4)
            )

    best = max(configurations, key=lambda item: item["macro_f1"])

    best_model = Pipeline([
        (
            "tfidf",
            TfidfVectorizer(
                ngram_range=tuple(best["ngram_range"]),
                sublinear_tf=True,
                max_features=40000
            )
        ),
        (
            "classifier",
            LogisticRegression(
                C=best["C"],
                max_iter=2000,
                class_weight="balanced",
                random_state=42
            )
        )
    ])

    best_model.fit(X_train, y_train)

    joblib.dump(
        best_model,
        OUTPUT_DIR / "best_meeting_model.joblib"
    )

    report = {
        "selected_model": "TF-IDF + Logistic Regression",
        "selection_metric": "development_macro_f1",
        "best_configuration": best,
        "all_configurations": configurations
    }

    with (OUTPUT_DIR / "tuning_results.json").open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(report, file, indent=4)

    print("\nBEST CONFIGURATION")
    print(best)
    print("\nSaved tuned model:", OUTPUT_DIR)


if __name__ == "__main__":
    main()
