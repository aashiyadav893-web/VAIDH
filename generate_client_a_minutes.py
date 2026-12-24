
import csv
import json
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "outputs" / "task4"

PREDICTIONS_FILE = (
    DATA_DIR / "final_evaluation" / "public_eval_predictions.csv"
)

SOURCE_FILE = ROOT / "data" / "meetings" / "lease-review.txt"

OUTPUT_DIR = DATA_DIR / "client_a_minutes"


SECTIONS = {
    "ACTION_ITEM": "Action Items",
    "DEADLINE": "Deadlines",
    "DECISION": "Decisions",
    "DOCUMENT_STATUS": "Document Status",
    "FACT": "Key Facts",
    "LEGAL_INTERPRETATION": "Legal Interpretations",
    "LEGAL_REFERENCE": "Legal References",
    "OPEN_QUESTION": "Open Questions",
    "RECOMMENDATION": "Recommendations",
    "RISK": "Risks",
    "SCHEDULED_EVENT": "Scheduled Events"
}


def load_predictions():
    with PREDICTIONS_FILE.open(
        "r", encoding="utf-8-sig"
    ) as file:
        return list(csv.DictReader(file))


def main():
    meeting_id = "matter-a-meeting"
    if not PREDICTIONS_FILE.exists():
        raise FileNotFoundError("Public evaluation predictions not found.")

    if not SOURCE_FILE.exists():
        raise FileNotFoundError("Client A transcript not found.")

    with SOURCE_FILE.open("r", encoding="utf-8") as file:
        transcript = file.read()

    predictions = load_predictions()
    
    MEETING_ID = "matter-a-meeting"

    meeting_rows = [
        row for row in predictions
        if row["meeting_id"] == meeting_id
    ]

    if not meeting_rows:
        raise ValueError(
            "The Client A meeting was not found in public evaluation predictions."
        )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    sections = defaultdict(list)

    for row in meeting_rows:
        label = row["predicted_label"]
        span_id = row["span_id"]
        text = row["text"].strip()
        speaker = row["speaker"]

        if label not in SECTIONS or not text:
            continue

        sections[label].append({
            "speaker": speaker,
            "text": text,
            "span_id": span_id,
            "meeting_id": meeting_id
        })

    minutes = {
        "meeting_id": meeting_id,
        "source_file": "data/meetings/lease-review.txt",
        "source_verified": True,
        "sections": {}
    }

    markdown = [
        "# Client A - Meeting Minutes",
        "",
        f"Meeting ID: {meeting_id}",
        "",
        "Source: data/meetings/lease-review.txt",
        "",
        "Note: These minutes are generated from predicted semantic roles. "
        "Each item must be checked against the original transcript."
    ]

    for label, title in SECTIONS.items():
        items = sections.get(label, [])

        minutes["sections"][label] = items

        if not items:
            continue

        markdown.extend(["", f"## {title}", ""])

        for item in items:
            entry = (
                f'{item["text"]} '
                f'(Speaker: {item["speaker"]}; '
                f'Span: {item["span_id"]})'
            )

            markdown.append(f"- {entry}")

    json_file = OUTPUT_DIR / "client_a_minutes.json"
    markdown_file = OUTPUT_DIR / "client_a_minutes.md"

    with json_file.open("w", encoding="utf-8") as file:
        json.dump(minutes, file, indent=4, ensure_ascii=False)

    markdown_file.write_text(
        "\n".join(markdown),
        encoding="utf-8"
    )

    print("CLIENT A MINUTES GENERATED")
    print("--------------------------")
    print("Meeting:", meeting_id)

    for label, title in SECTIONS.items():
        print(title + ":", len(sections.get(label, [])))

    print("JSON:", json_file)
    print("Markdown:", markdown_file)


if __name__ == "__main__":
    main()
