
import json
import csv
from pathlib import Path

import joblib
from sklearn.pipeline import Pipeline, FeatureUnion
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.metrics import accuracy_score, f1_score, classification_report


ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "outputs" / "task4"

TRAIN_FILE = DATA_DIR / "train_contextual.jsonl"
DEV_FILE = DATA_DIR / "dev_contextual.jsonl"

OUTPUT_DIR = DATA_DIR / "svm_model"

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

    X_train = [row["context"] for row in train]
    y_train = [row["label"] for row in train]

    X_dev = [row["context"] for row in dev]
    y_dev = [row["label"] for row in dev]

    model = Pipeline([
        (
            "features",
            FeatureUnion([
                (
                    "word",
                    TfidfVectorizer(
                        analyzer="word",
                        ngram_range=(1, 2),
                        max_features=40000,
                        sublinear_tf=True
                    )
                ),
                (
                    "character",
                    TfidfVectorizer(
                        analyzer="char",
                        ngram_range=(2, 5),
                        max_features=40000,
                        sublinear_tf=True
                    )
                )
            ])
        ),
        (
            "classifier",
            LinearSVC(
                C=1.0,
                class_weight="balanced",
                random_state=42
            )
        )
    ])

    print("Training SVM model...")
    model.fit(X_train, y_train)

    predictions = model.predict(X_dev)

    accuracy = accuracy_score(y_dev, predictions)

    macro_f1 = f1_score(
        y_dev,
        predictions,
        labels=LABELS,
        average="macro",
        zero_division=0
    )

    report = classification_report(
        y_dev,
        predictions,
        labels=LABELS,
        output_dict=True,
        zero_division=0
    )

    metrics = {
        "model": "Word and Character TF-IDF + LinearSVC",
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

        for row, actual, predicted in zip(
            dev, y_dev, predictions
        ):
            writer.writerow([
                row["meeting_id"],
                row["span_id"],
                row["text"],
                actual,
                predicted
            ])

    joblib.dump(model, OUTPUT_DIR / "meeting_role_svm.joblib")

    print("\nSVM DEVELOPMENT RESULTS")
    print("-----------------------")
    print("Accuracy:", round(accuracy, 4))
    print("Macro-F1:", round(macro_f1, 4))
    print("\nPer-class results:")

    print(classification_report(
        y_dev,
        predictions,
        labels=LABELS,
        zero_division=0
    ))

    print("Saved model and metrics:", OUTPUT_DIR)


if __name__ == "__main__":
    main()
