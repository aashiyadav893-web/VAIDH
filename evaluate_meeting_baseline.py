
import csv
import json
from pathlib import Path

import joblib
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    f1_score
)


ROOT = Path(__file__).resolve().parent

DATA_FILE = ROOT / "outputs" / "task4" / "public_eval_prepared.jsonl"
MODEL_FILE = ROOT / "outputs" / "task4" / "baseline" / "baseline_model.joblib"
OUTPUT_DIR = ROOT / "outputs" / "task4" / "baseline"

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


def load_data():
    records = []

    with DATA_FILE.open("r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                records.append(json.loads(line))

    return records


def main():
    if not MODEL_FILE.exists():
        raise FileNotFoundError(
            "Baseline model not found. Run meeting_role_baseline.py first."
        )

    model = joblib.load(MODEL_FILE)
    records = load_data()

    texts = []
    actual_labels = []
    metadata = []

    for record in records:
        for span in record["spans"]:
            text = span.get("text", "").strip()
            label = span.get("label", "").strip()

            if text and label in LABELS:
                texts.append(text)
                actual_labels.append(label)
                metadata.append({
                    "meeting_id": record.get("meeting_id", ""),
                    "span_id": span.get("span_id", ""),
                    "text": text
                })

    if not texts:
        raise ValueError("No valid public evaluation spans found.")

    predictions = model.predict(texts)

    accuracy = accuracy_score(actual_labels, predictions)

    macro_f1 = f1_score(
        actual_labels,
        predictions,
        labels=LABELS,
        average="macro",
        zero_division=0
    )

    report = classification_report(
        actual_labels,
        predictions,
        labels=LABELS,
        output_dict=True,
        zero_division=0
    )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    prediction_file = OUTPUT_DIR / "public_eval_predictions.csv"

    with prediction_file.open(
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "meeting_id",
                "span_id",
                "text",
                "actual_label",
                "predicted_label"
            ]
        )

        writer.writeheader()

        for item, actual, predicted in zip(
            metadata,
            actual_labels,
            predictions
        ):
            writer.writerow({
                **item,
                "actual_label": actual,
                "predicted_label": predicted
            })

    metrics = {
        "model": "TF-IDF + Logistic Regression",
        "evaluation_split": "public_eval",
        "evaluation_spans": len(texts),
        "accuracy": float(accuracy),
        "macro_f1": float(macro_f1),
        "classification_report": report
    }

    with (OUTPUT_DIR / "public_eval_metrics.json").open(
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(metrics, file, indent=4)

    print("PUBLIC EVALUATION BASELINE")
    print("--------------------------")
    print("Spans:", len(texts))
    print("Accuracy:", round(accuracy, 4))
    print("Macro F1:", round(macro_f1, 4))
    print("\nPer-class results:")

    print(
        classification_report(
            actual_labels,
            predictions,
            labels=LABELS,
            zero_division=0
        )
    )

    print("Saved:", prediction_file)


if __name__ == "__main__":
    main()
