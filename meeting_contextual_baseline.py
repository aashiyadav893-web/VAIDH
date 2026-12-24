
import json
import csv
from pathlib import Path

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, f1_score, classification_report


ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "outputs" / "task4"
OUTPUT_DIR = DATA_DIR / "contextual_baseline"

TRAIN_FILE = DATA_DIR / "train_contextual.jsonl"
DEV_FILE = DATA_DIR / "dev_contextual.jsonl"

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
    rows = []

    with path.open("r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                rows.append(json.loads(line))

    return rows


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    train = load_data(TRAIN_FILE)
    dev = load_data(DEV_FILE)

    train_texts = [row["context"] for row in train]
    train_labels = [row["label"] for row in train]

    dev_texts = [row["context"] for row in dev]
    dev_labels = [row["label"] for row in dev]

    model = Pipeline([
        (
            "tfidf",
            TfidfVectorizer(
                ngram_range=(1, 2),
                sublinear_tf=True,
                max_features=30000
            )
        ),
        (
            "classifier",
            LogisticRegression(
                max_iter=2000,
                class_weight="balanced",
                random_state=42
            )
        )
    ])

    model.fit(train_texts, train_labels)

    predictions = model.predict(dev_texts)

    accuracy = accuracy_score(dev_labels, predictions)

    macro_f1 = f1_score(
        dev_labels,
        predictions,
        labels=LABELS,
        average="macro",
        zero_division=0
    )

    report = classification_report(
        dev_labels,
        predictions,
        labels=LABELS,
        output_dict=True,
        zero_division=0
    )

    metrics = {
        "model": "TF-IDF + Logistic Regression with dialogue context",
        "training_spans": len(train),
        "development_spans": len(dev),
        "accuracy": float(accuracy),
        "macro_f1": float(macro_f1),
        "classification_report": report
    }

    with (OUTPUT_DIR / "metrics.json").open("w", encoding="utf-8") as file:
        json.dump(metrics, file, indent=4)

    with (OUTPUT_DIR / "dev_predictions.csv").open(
        "w", encoding="utf-8-sig", newline=""
    ) as file:
        writer = csv.writer(file)
        writer.writerow([
            "meeting_id",
            "span_id",
            "text",
            "actual_label",
            "predicted_label"
        ])

        for row, actual, predicted in zip(dev, dev_labels, predictions):
            writer.writerow([
                row["meeting_id"],
                row["span_id"],
                row["text"],
                actual,
                predicted
            ])

    joblib.dump(model, OUTPUT_DIR / "contextual_baseline.joblib")

    print("CONTEXTUAL BASELINE")
    print("-------------------")
    print("Training spans:", len(train))
    print("Development spans:", len(dev))
    print("Accuracy:", round(accuracy, 4))
    print("Macro F1:", round(macro_f1, 4))
    print("\nPer-class results:")
    print(classification_report(
        dev_labels,
        predictions,
        labels=LABELS,
        zero_division=0
    ))

    print("Saved model and metrics in:", OUTPUT_DIR)


if __name__ == "__main__":
    main()
