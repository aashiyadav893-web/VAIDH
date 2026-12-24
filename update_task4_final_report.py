
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

REPORT_FILE = ROOT / "outputs" / "task4" / "task4_final_report.json"
CLAIM_FILE = ROOT / "outputs" / "task4" / "claim_checker_evaluation.json"


def main():
    with REPORT_FILE.open("r", encoding="utf-8") as file:
        report = json.load(file)

    with CLAIM_FILE.open("r", encoding="utf-8") as file:
        claims = json.load(file)

    report["claim_checker_evaluation"] = {
        "total_claims": claims["total_claims"],
        "correct_predictions": claims["correct_predictions"],
        "accuracy": claims["accuracy"],
        "supported_claims": claims["supported_claims"],
        "supported_claims_accepted": claims["supported_claims_accepted"],
        "unsupported_claims": claims["unsupported_claims"],
        "false_acceptances": claims["false_acceptances"],
        "false_acceptance_rate": claims["false_acceptance_rate"],
        "needs_review_predictions": claims["needs_review_predictions"],
        "errors": claims["errors"]
    }

    with REPORT_FILE.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False)

    print("Task 4 final report updated successfully.")
    print("Claim checker accuracy:", claims["accuracy"])
    print("Supported claims accepted:", claims["supported_claims_accepted"])
    print("False acceptance rate:", claims["false_acceptance_rate"])
    print("Errors:", len(claims["errors"]))
    print("Saved:", REPORT_FILE)


if __name__ == "__main__":
    main()

