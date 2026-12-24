
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent

REFERENCE_FILE = ROOT / "data" / "references" / "claim_checks.jsonl"
RESULT_FILE = ROOT / "outputs" / "task4" / "claim_check_results.json"
OUTPUT_FILE = ROOT / "outputs" / "task4" / "claim_checker_evaluation.json"


def load_jsonl(path):
    records = []

    with path.open("r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                records.append(json.loads(line))

    return records


def convert_reference(reference):
    if reference == "supported_as_party_assertion":
        return "SUPPORTED"

    return "UNSUPPORTED"


def main():
    references = load_jsonl(REFERENCE_FILE)

    with RESULT_FILE.open("r", encoding="utf-8") as file:
        predictions = json.load(file)["results"]

    prediction_map = {
        item["claim_id"]: item["decision"]
        for item in predictions
    }

    correct = 0
    false_acceptances = 0
    supported_total = 0
    supported_accepted = 0
    unsupported_total = 0
    needs_review = 0
    errors = []

    for record in references:
        claim_id = record["claim_id"]

        expected = convert_reference(record["reference_status"])
        predicted = prediction_map.get(claim_id, "NEEDS_REVIEW")

        if expected == "SUPPORTED":
            supported_total += 1

            if predicted == "SUPPORTED":
                supported_accepted += 1

        else:
            unsupported_total += 1

            if predicted == "SUPPORTED":
                false_acceptances += 1

        if predicted == "NEEDS_REVIEW":
            needs_review += 1

        if predicted == expected:
            correct += 1
        else:
            errors.append({
                "claim_id": claim_id,
                "expected": expected,
                "predicted": predicted
            })

    total = len(references)

    accuracy = correct / total if total else 0
    false_acceptance_rate = (
        false_acceptances / unsupported_total
        if unsupported_total else 0
    )

    report = {
        "total_claims": total,
        "correct_predictions": correct,
        "accuracy": round(accuracy, 4),
        "supported_claims": supported_total,
        "supported_claims_accepted": supported_accepted,
        "unsupported_claims": unsupported_total,
        "false_acceptances": false_acceptances,
        "false_acceptance_rate": round(false_acceptance_rate, 4),
        "needs_review_predictions": needs_review,
        "errors": errors
    }

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("CLAIM CHECKER EVALUATION")
    print("-----------------------")
    print("Total:", total)
    print("Correct:", correct)
    print("Accuracy:", report["accuracy"])
    print("Supported accepted:", supported_accepted, "/", supported_total)
    print("False acceptances:", false_acceptances)
    print("False acceptance rate:", report["false_acceptance_rate"])
    print("Needs review:", needs_review)
    print("Errors:", len(errors))
    print("Saved:", OUTPUT_FILE)


if __name__ == "__main__":
    main()
