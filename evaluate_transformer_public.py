
import json
import csv
from pathlib import Path

import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    classification_report,
    confusion_matrix
)

BASE_DIR = Path(__file__).resolve().parent

MODEL_DIR = BASE_DIR / "outputs/task4/transformer/best_model"
EVAL_FILE = BASE_DIR / "outputs/task4/public_eval_contextual.jsonl"
OUTPUT_DIR = BASE_DIR / "outputs/task4/transformer/public_evaluation"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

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

MAX_LENGTH = 128
BATCH_SIZE = 16


def load_data():
    records = []

    with open(EVAL_FILE, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                records.append(json.loads(line))

    return records


def main():
    print("Loading public evaluation data...")

    records = load_data()

    if not records:
        raise ValueError("Public evaluation file is empty.")

    tokenizer = AutoTokenizer.from_pretrained(str(MODEL_DIR))
    model = AutoModelForSequenceClassification.from_pretrained(
        str(MODEL_DIR)
    )

    device = torch.device(
        "cuda" if torch.cuda.is_available() else "cpu"
    )

    model.to(device)
    model.eval()

    actual_labels = []
    predicted_labels = []
    predictions = []

    print("Evaluating", len(records), "spans...")
    print("Device:", device)

    for start in range(0, len(records), BATCH_SIZE):
        batch = records[start:start + BATCH_SIZE]

        texts = [row["context"] for row in batch]

        encoded = tokenizer(
            texts,
            padding=True,
            truncation=True,
            max_length=MAX_LENGTH,
            return_tensors="pt"
        )

        encoded = {
            key: value.to(device)
            for key, value in encoded.items()
        }

        with torch.no_grad():
            outputs = model(**encoded)
            predicted_ids = torch.argmax(
                outputs.logits,
                dim=1
            ).cpu().tolist()

        for row, predicted_id in zip(batch, predicted_ids):
            actual = row["label"]
            predicted = LABELS[predicted_id]

            actual_labels.append(actual)
            predicted_labels.append(predicted)

            predictions.append({
                "meeting_id": row["meeting_id"],
                "span_id": row["span_id"],
                "turn_id": row["turn_id"],
                "speaker": row["speaker"],
                "text": row["text"],
                "actual_label": actual,
                "predicted_label": predicted
            })

        print(
            "Processed:",
            min(start + BATCH_SIZE, len(records)),
            "/",
            len(records)
        )

    accuracy = accuracy_score(
        actual_labels,
        predicted_labels
    )

    macro_f1 = f1_score(
        actual_labels,
        predicted_labels,
        labels=LABELS,
        average="macro",
        zero_division=0
    )

    report = classification_report(
        actual_labels,
        predicted_labels,
        labels=LABELS,
        output_dict=True,
        zero_division=0
    )

    matrix = confusion_matrix(
        actual_labels,
        predicted_labels,
        labels=LABELS
    )

    prediction_file = OUTPUT_DIR / "public_eval_predictions.csv"

    with open(
        prediction_file,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(predictions[0].keys())
        )
        writer.writeheader()
        writer.writerows(predictions)

    results = {
        "evaluation_split": "public_eval",
        "total_spans": len(records),
        "accuracy": accuracy,
        "macro_f1": macro_f1,
        "labels": LABELS,
        "classification_report": report,
        "confusion_matrix": matrix.tolist()
    }

    metrics_file = OUTPUT_DIR / "public_eval_metrics.json"

    with open(
        metrics_file,
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(results, file, indent=4)

    print("\nPUBLIC EVALUATION RESULTS")
    print("-------------------------")
    print("Total spans:", len(records))
    print("Accuracy:", round(accuracy, 4))
    print("Macro-F1:", round(macro_f1, 4))

    print("\nPer-class results:")
    for label in LABELS:
        values = report[label]
        print(
            label,
            "| Precision:", round(values["precision"], 4),
            "| Recall:", round(values["recall"], 4),
            "| F1:", round(values["f1-score"], 4),
            "| Support:", values["support"]
        )

    print("\nSaved predictions:", prediction_file)
    print("Saved metrics:", metrics_file)


if __name__ == "__main__":
    main()
