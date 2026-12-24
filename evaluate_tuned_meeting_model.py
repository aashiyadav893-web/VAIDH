
import json
import csv
from pathlib import Path

import joblib
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    classification_report,
    confusion_matrix
)

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "outputs" / "task4"

MODEL_FILE = DATA_DIR / "tuned_baseline" / "best_meeting_model.joblib"
EVAL_FILE = DATA_DIR / "public_eval_contextual.jsonl"

OUTPUT_DIR = DATA_DIR / "final_evaluation"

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
    records = []

    with path.open("r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                records.append(json.loads(line))

    return records


def main():
    if not MODEL_FILE.exists():
        raise FileNotFoundError("Tuned model not found.")

    if not EVAL_FILE.exists():
        raise FileNotFoundError(
            "Run prepare_public_eval_context.py first."
        )

    model = joblib.load(MODEL_FILE)
    records = load_data(EVAL_FILE)

    texts = [row["context"] for row in records]
    actual = [row["label"] for row in records]

    predictions = model.predict(texts)

    accuracy = accuracy_score(actual, predictions)

    macro_f1 = f1_score(
        actual,
        predictions,
        labels=LABELS,
        average="macro",
        zero_division=0
    )

    report = classification_report(
        actual,
        predictions,
        labels=LABELS,
        output_dict=True,
        zero_division=0
    )

    matrix = confusion_matrix(
        actual,
        predictions,
        labels=LABELS
    )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with (OUTPUT_DIR / "public_eval_predictions.csv").open(
        "w", encoding="utf-8-sig", newline=""
    ) as file:
        writer = csv.writer(file)

        writer.writerow([
            "meeting_id",
            "span_id",
            "turn_id",
            "speaker",
            "text",
            "actual_label",
            "predicted_label"
        ])

        for row, true_label, predicted_label in zip(
            records, actual, predictions
        ):
            writer.writerow([
                row.get("meeting_id"),
                row.get("span_id"),
                row.get("turn_id"),
                row.get("speaker"),
                row.get("text"),
                true_label,
                predicted_label
            ])

    results = {
        "model": "Tuned TF-IDF + Logistic Regression with context",
        "evaluation_split": "public_eval",
        "evaluation_spans": len(records),
        "accuracy": float(accuracy),
        "macro_f1": float(macro_f1),
        "classification_report": report,
        "confusion_matrix_labels": LABELS,
        "confusion_matrix": matrix.tolist()
    }

    with (OUTPUT_DIR / "metrics.json").open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(results, file, indent=4)

    print("CORRECTED PUBLIC EVALUATION")
    print("---------------------------")
    print("Spans:", len(records))
    print("Accuracy:", round(accuracy, 4))
    print("Macro-F1:", round(macro_f1, 4))

    print("\nPer-class results:")
    print(classification_report(
        actual,
        predictions,
        labels=LABELS,
        zero_division=0
    ))

    print("\nSaved:", OUTPUT_DIR)


if __name__ == "__main__":
    main()

