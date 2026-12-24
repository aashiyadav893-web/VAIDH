
import csv
import json
from pathlib import Path
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score
)

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "outputs/task4"

PREDICTIONS_FILE = (
    OUTPUT_DIR / "final_evaluation/public_eval_predictions.csv"
)

EVIDENCE_FILE = (
    OUTPUT_DIR / "client_a_minutes/verified_evidence.csv"
)

MINUTES_FILE = (
    OUTPUT_DIR / "client_a_minutes/client_a_final_minutes.json"
)

REPORT_FILE = OUTPUT_DIR / "task4_final_report.json"


def read_csv(path):
    with path.open(
        "r", encoding="utf-8-sig", newline=""
    ) as file:
        return list(csv.DictReader(file))


def main():
    predictions = read_csv(PREDICTIONS_FILE)
    evidence = read_csv(EVIDENCE_FILE)

    if not predictions:
        raise ValueError("No public evaluation predictions found.")

    actual = [row["actual_label"] for row in predictions]
    predicted = [row["predicted_label"] for row in predictions]

    labels = sorted(set(actual) | set(predicted))

    accuracy = accuracy_score(actual, predicted)
    macro_f1 = f1_score(
        actual, predicted,
        labels=labels,
        average="macro",
        zero_division=0
    )

    per_class = classification_report(
        actual,
        predicted,
        labels=labels,
        output_dict=True,
        zero_division=0
    )

    matrix = confusion_matrix(
        actual, predicted, labels=labels
    )

    verified = sum(
        row["verification_status"] == "VERIFIED"
        for row in evidence
    )

    mismatched = sum(
        row["verification_status"] == "OFFSET_OR_TEXT_MISMATCH"
        for row in evidence
    )

    missing = sum(
        row["verification_status"] == "MISSING_PREDICTION"
        for row in evidence
    )

    with MINUTES_FILE.open("r", encoding="utf-8") as file:
        minutes = json.load(file)

    section_counts = {
        section: len(items)
        for section, items in minutes["sections"].items()
    }

    report = {
        "project": "VAIDH",
        "task": "Task 4",
        "meeting_classifier": {
            "evaluation_split": "public_eval",
            "evaluation_spans": len(predictions),
            "accuracy": round(float(accuracy), 4),
            "macro_f1": round(float(macro_f1), 4),
            "per_class_metrics": {
                label: {
                    "precision": round(
                        per_class[label]["precision"], 4
                    ),
                    "recall": round(
                        per_class[label]["recall"], 4
                    ),
                    "f1_score": round(
                        per_class[label]["f1-score"], 4
                    ),
                    "support": int(per_class[label]["support"])
                }
                for label in labels
            },
            "confusion_matrix": {
                "labels": labels,
                "values": matrix.tolist()
            }
        },
        "client_a_evidence_verification": {
            "total_spans": len(evidence),
            "verified": verified,
            "mismatched": mismatched,
            "missing_predictions": missing
        },
        "client_a_minutes": {
            "generated": True,
            "meeting_id": minutes["meeting_id"],
            "section_counts": section_counts
        },
        "limitations": [
            "Semantic role predictions require human review.",
            "Action status uses keyword-based rules.",
            "Risk and open-question classifications require manual inspection.",
            "Local authorization tests do not establish deployed API security."
        ]
    }

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with REPORT_FILE.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=2, ensure_ascii=False)

    print("TASK 4 EVALUATION REPORT")
    print("-----------------------")
    print("Evaluation spans:", len(predictions))
    print("Accuracy:", round(float(accuracy), 4))
    print("Macro-F1:", round(float(macro_f1), 4))
    print("\nPer-class metrics:")

    for label in labels:
        metrics = per_class[label]
        print(
            f"{label}: "
            f"Precision={metrics['precision']:.3f}, "
            f"Recall={metrics['recall']:.3f}, "
            f"F1={metrics['f1-score']:.3f}, "
            f"Support={int(metrics['support'])}"
        )

    print("\nClient A evidence:")
    print("Verified:", verified)
    print("Mismatched:", mismatched)
    print("Missing:", missing)

    print("\nReport saved:", REPORT_FILE)


if __name__ == "__main__":
    main()

