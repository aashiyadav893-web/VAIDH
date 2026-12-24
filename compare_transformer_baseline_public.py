
import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.metrics import accuracy_score, f1_score

BASE = Path(__file__).resolve().parent
TASK4 = BASE / "outputs/task4"

EVAL_FILE = TASK4 / "public_eval_contextual.jsonl"
TRANSFORMER_FILE = (
    TASK4 / "transformer/public_evaluation/public_eval_predictions.csv"
)

BASELINE_FILE = TASK4 / "tuned_baseline/best_meeting_model.joblib"

OUTPUT_DIR = TASK4 / "final_comparison"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def main():
    records = []

    with open(EVAL_FILE, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                records.append(json.loads(line))

    data = pd.DataFrame(records)

    transformer = pd.read_csv(TRANSFORMER_FILE)

    if len(data) != len(transformer):
        raise ValueError("Evaluation record counts do not match.")

    if data["span_id"].tolist() != transformer["span_id"].tolist():
        raise ValueError("Span order does not match between predictions.")

    baseline_model = joblib.load(BASELINE_FILE)

    texts = data["context"].tolist()
    baseline_predictions = baseline_model.predict(texts)

    actual = data["label"].tolist()
    transformer_predictions = transformer["predicted_label"].tolist()

    labels = [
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

    baseline_accuracy = accuracy_score(actual, baseline_predictions)
    baseline_f1 = f1_score(
        actual,
        baseline_predictions,
        labels=labels,
        average="macro",
        zero_division=0
    )

    transformer_accuracy = accuracy_score(actual, transformer_predictions)
    transformer_f1 = f1_score(
        actual,
        transformer_predictions,
        labels=labels,
        average="macro",
        zero_division=0
    )

    results = {
        "evaluation_split": "public_eval",
        "total_spans": len(data),
        "baseline": {
            "model": "Tuned TF-IDF baseline",
            "accuracy": baseline_accuracy,
            "macro_f1": baseline_f1
        },
        "transformer": {
            "model": "Fine-tuned DistilBERT",
            "accuracy": transformer_accuracy,
            "macro_f1": transformer_f1
        },
        "absolute_macro_f1_improvement": (
            transformer_f1 - baseline_f1
        )
    }

    output_file = OUTPUT_DIR / "model_comparison_public.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4)

    print("\nPUBLIC EVALUATION MODEL COMPARISON")
    print("----------------------------------")
    print("Total spans:", len(data))

    print("\nTuned TF-IDF baseline")
    print("Accuracy:", round(baseline_accuracy, 4))
    print("Macro-F1:", round(baseline_f1, 4))

    print("\nFine-tuned DistilBERT")
    print("Accuracy:", round(transformer_accuracy, 4))
    print("Macro-F1:", round(transformer_f1, 4))

    print("\nAbsolute Macro-F1 improvement:",
          round(transformer_f1 - baseline_f1, 4))

    print("\nSaved:", output_file)


if __name__ == "__main__":
    main()
