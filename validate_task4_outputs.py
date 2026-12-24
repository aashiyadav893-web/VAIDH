
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
TASK4 = BASE / "outputs/task4"

REQUIRED_FILES = [
    "train_contextual.jsonl",
    "dev_contextual.jsonl",
    "public_eval_contextual.jsonl",
    "final_evaluation/public_eval_predictions.csv",
    "tuned_baseline/best_meeting_model.joblib",
    "tuned_baseline/tuning_results.json",
    "client_a_minutes/verified_evidence.csv",
    "client_a_minutes/client_a_final_minutes.json",
    "client_a_minutes/client_a_final_minutes.md",
    "task4_final_report.json",
    "transformer/best_model/config.json",
    "transformer/training_metrics.json",
    "transformer/dev_predictions.csv",
    "transformer/public_evaluation/public_eval_predictions.csv",
    "transformer/public_evaluation/public_eval_metrics.json",
    "final_comparison/model_comparison_public.json"
]


def load_json(path):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def main():
    print("TASK 4 FILE VALIDATION")
    print("----------------------")

    missing = []

    for relative_path in REQUIRED_FILES:
        path = TASK4 / relative_path

        if path.exists():
            print("PASS:", relative_path)
        else:
            print("FAIL:", relative_path)
            missing.append(relative_path)

    print("\nMETRIC VALIDATION")
    print("-----------------")

    if missing:
        print("Cannot complete metric validation.")
        print("Missing files:", len(missing))
        return

    report = load_json(TASK4 / "task4_final_report.json")

    transformer = load_json(
        TASK4 / "transformer/public_evaluation/public_eval_metrics.json"
    )

    comparison = load_json(
        TASK4 / "final_comparison/model_comparison_public.json"
    )

    accuracy = transformer["accuracy"]
    macro_f1 = transformer["macro_f1"]

    baseline_f1 = comparison["baseline"]["macro_f1"]
    compared_transformer_f1 = comparison["transformer"]["macro_f1"]

    print("Evaluation spans:", transformer["total_spans"])
    print("Transformer accuracy:", round(accuracy, 4))
    print("Transformer Macro-F1:", round(macro_f1, 4))
    print("Baseline Macro-F1:", round(baseline_f1, 4))

    checks = [
        (
            "Report contains transformer evaluation",
            "transformer_public_evaluation" in report
        ),
        (
            "Report identifies Fine-tuned DistilBERT",
            report.get("primary_model") == "Fine-tuned DistilBERT"
        ),
        (
            "Comparison uses the same public evaluation split",
            comparison.get("evaluation_split") == "public_eval"
        ),
        (
            "Comparison contains 337 spans",
            comparison.get("total_spans") == transformer["total_spans"]
        ),
        (
            "Transformer scores match",
            abs(macro_f1 - compared_transformer_f1) < 1e-9
        ),
        (
            "Transformer outperforms baseline",
            macro_f1 > baseline_f1
        )
    ]

    print("\nCONSISTENCY CHECKS")
    print("------------------")

    failed = []

    for description, passed in checks:
        print(("PASS: " if passed else "FAIL: ") + description)

        if not passed:
            failed.append(description)

    print("\nMissing files:", len(missing))
    print("Failed checks:", len(failed))

    if not missing and not failed:
        print("\nAll Task 4 file and metric checks passed.")
    else:
        print("\nTask 4 validation needs correction.")


if __name__ == "__main__":
    main()

