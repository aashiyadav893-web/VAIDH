
import csv
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

MEETING_ID = "matter-a-meeting"

CONTEXT_FILE = BASE_DIR / "outputs/task4/public_eval_contextual.jsonl"
PREDICTIONS_FILE = BASE_DIR / "outputs/task4/final_evaluation/public_eval_predictions.csv"

OUTPUT_DIR = BASE_DIR / "outputs/task4/client_a_minutes"
OUTPUT_FILE = OUTPUT_DIR / "verified_evidence.csv"


def load_jsonl(path):
    records = []

    with path.open("r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                records.append(json.loads(line))

    return records


def main():
    contextual_records = load_jsonl(CONTEXT_FILE)

    meeting_records = [
        row for row in contextual_records
        if row["meeting_id"] == MEETING_ID
    ]

    if not meeting_records:
        raise ValueError("Client A meeting not found in contextual data.")

    source_files = {
        row["source_file"] for row in meeting_records
    }

    if len(source_files) != 1:
        raise ValueError("Expected exactly one transcript source file.")

    transcript_path = BASE_DIR / next(iter(source_files))
    transcript = transcript_path.read_text(encoding="utf-8")

    with PREDICTIONS_FILE.open(
        "r", encoding="utf-8-sig", newline=""
    ) as file:
        predictions = list(csv.DictReader(file))

    prediction_map = {
        row["span_id"]: row
        for row in predictions
        if row["meeting_id"] == MEETING_ID
    }

    results = []

    for row in meeting_records:
        prediction = prediction_map.get(row["span_id"])

        if prediction is None:
            status = "MISSING_PREDICTION"
            verified_text = ""
            predicted_label = ""
        else:
            start = int(row["start"])
            end = int(row["end"])

            verified_text = transcript[start:end]
            predicted_label = prediction["predicted_label"]

            if verified_text == row["text"]:
                status = "VERIFIED"
            else:
                status = "OFFSET_OR_TEXT_MISMATCH"

        results.append({
            "meeting_id": MEETING_ID,
            "span_id": row["span_id"],
            "turn_id": row["turn_id"],
            "speaker": row["speaker"],
            "start": row["start"],
            "end": row["end"],
            "predicted_label": predicted_label,
            "expected_text": row["text"],
            "transcript_text": verified_text,
            "verification_status": status
        })

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open(
        "w", encoding="utf-8-sig", newline=""
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=results[0].keys()
        )
        writer.writeheader()
        writer.writerows(results)

    verified = sum(
        row["verification_status"] == "VERIFIED"
        for row in results
    )

    mismatched = sum(
        row["verification_status"] == "OFFSET_OR_TEXT_MISMATCH"
        for row in results
    )

    missing = sum(
        row["verification_status"] == "MISSING_PREDICTION"
        for row in results
    )

    print("Client A transcript evidence verification")
    print("------------------------------------------")
    print("Meeting:", MEETING_ID)
    print("Total spans:", len(results))
    print("Verified:", verified)
    print("Mismatched:", mismatched)
    print("Missing predictions:", missing)
    print("Output:", OUTPUT_FILE)


if __name__ == "__main__":
    main()
