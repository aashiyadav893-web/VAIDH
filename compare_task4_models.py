
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "outputs/task4"

BASELINE_F1 = 0.235

FINAL_REPORT = OUTPUT_DIR / "task4_final_report.json"

OUTPUT_FILE = OUTPUT_DIR / "model_comparison.json"


def main():
    with FINAL_REPORT.open("r", encoding="utf-8") as file:
        report = json.load(file)

    tuned_f1 = report["meeting_classifier"]["macro_f1"]

    improvement = tuned_f1 - BASELINE_F1

    relative_improvement = (
        (improvement / BASELINE_F1) * 100
        if BASELINE_F1 else 0
    )

    result = {
        "baseline": {
            "model": "Contextual TF-IDF Logistic Regression",
            "macro_f1": BASELINE_F1
        },
        "tuned": {
            "model": "Tuned contextual meeting classifier",
            "macro_f1": tuned_f1
        },
        "absolute_improvement": round(improvement, 4),
        "relative_improvement_percent": round(
            relative_improvement, 2
        ),
        "interpretation": (
            "Tuned model improved over baseline."
            if improvement > 0
            else "Tuned model did not improve over baseline."
            if improvement < 0
            else "Both models achieved equal Macro-F1."
        )
    }

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        json.dump(result, file, indent=2)

    print("MODEL COMPARISON")
    print("----------------")
    print("Baseline Macro-F1:", BASELINE_F1)
    print("Tuned Macro-F1:", tuned_f1)
    print("Absolute improvement:", round(improvement, 4))
    print("Relative improvement:", round(relative_improvement, 2), "%")
    print(result["interpretation"])
    print("Saved:", OUTPUT_FILE)


if __name__ == "__main__":
    main()
