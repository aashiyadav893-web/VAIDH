
import json
import csv
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import (
    classification_report,
    f1_score,
    accuracy_score
)


ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "outputs" / "task4"
OUTPUT_DIR = ROOT / "outputs" / "task4" / "baseline"

TRAIN_FILE = DATA_DIR / "train_prepared.jsonl"
DEV_FILE = DATA_DIR / "dev_prepared.jsonl"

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


def load_jsonl(path):
    records = []

    with path.open("r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                records.append(json.loads(line))

    return records


def collect_spans(records):
    texts = []
    labels = []

    for record in records:
        for span in record["spans"]:
            text = span.get("text", "").strip()
            label = span.get("label", "").strip()

            if text and label in LABELS:
                texts.append(text)
                labels.append(label)

    return texts, labels


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    train_records = load_jsonl(TRAIN_FILE)
    dev_records = load_jsonl(DEV_FILE)

    train_texts, train_labels = collect_spans(train_records)
    dev_texts, dev_labels = collect_spans(dev_records)

    if not train_texts or not dev_texts:
        raise ValueError("Training or development data is empty.")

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

    print("MEETING ROLE BASELINE")
    print("---------------------")
    print("Training spans:", len(train_texts))
    print("Development spans:", len(dev_texts))
    print("Accuracy:", round(accuracy, 4))
    print("Macro F1:", round(macro_f1, 4))

    print("\nPer-class results:")
    print(
        classification_report(
            dev_labels,
            predictions,
            labels=LABELS,
            zero_division=0
        )
    )

    prediction_file = OUTPUT_DIR / "dev_predictions.csv"

    with prediction_file.open(
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as file:
        writer = csv.writer(file)
        writer.writerow(["text", "actual_label", "predicted_label"])

        for text, actual, predicted in zip(
            dev_texts,
            dev_labels,
            predictions
        ):
            writer.writerow([text, actual, predicted])

    metrics = {
        "model": "TF-IDF + Logistic Regression",
        "training_spans": len(train_texts),
        "development_spans": len(dev_texts),
        "accuracy": float(accuracy),
        "macro_f1": float(macro_f1),
        "classification_report": report
    }

    with (OUTPUT_DIR / "metrics.json").open(
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(metrics, file, indent=4)

    import joblib
    joblib.dump(model, OUTPUT_DIR / "baseline_model.joblib")

    print("\nSaved baseline model and evaluation files.")


if __name__ == "__main__":
    main()
