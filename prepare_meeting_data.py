
import json
import hashlib
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data" / "meetings"
OUTPUT_DIR = ROOT / "outputs" / "task4"

SPLITS = ["train", "dev", "public_eval"]

LABELS = [
    "FACT",
    "LEGAL_REFERENCE",
    "LEGAL_INTERPRETATION",
    "DOCUMENT_STATUS",
    "ACTION_ITEM",
    "DECISION",
    "RECOMMENDATION",
    "OPEN_QUESTION",
    "RISK",
    "SCHEDULED_EVENT",
    "DEADLINE",
    "OTHER"
]


def load_jsonl(path):
    records = []

    with path.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue

            try:
                records.append(json.loads(line))
            except json.JSONDecodeError as error:
                raise ValueError(
                    f"Invalid JSON in {path}, line {line_number}: {error}"
                )

    return records


def load_transcript(source_file):
    transcript_path = ROOT / source_file

    if not transcript_path.exists():
        raise FileNotFoundError(
            f"Transcript not found: {transcript_path}"
        )

    return transcript_path.read_text(encoding="utf-8")


def validate_meeting(record, expected_split):
    required_fields = {
        "meeting_id",
        "source_file",
        "split",
        "source_sha256",
        "meeting_date",
        "spans"
    }

    missing = required_fields - set(record.keys())

    if missing:
        raise ValueError(
            f"{record.get('meeting_id', 'Unknown meeting')}: "
            f"Missing fields {sorted(missing)}"
        )

    if record["split"] != expected_split:
        raise ValueError(
            f"Incorrect split for {record['meeting_id']}"
        )

    transcript = load_transcript(record["source_file"])

    actual_hash = hashlib.sha256(
        transcript.encode("utf-8")
    ).hexdigest()

    if actual_hash != record["source_sha256"]:
        raise ValueError(
            f"Transcript hash mismatch: {record['meeting_id']}"
        )

    prepared_spans = []

    for span in record["spans"]:
        start = span["offset_start"]
        end = span["offset_end"]
        label = span["label"]
        text = span["text"]

        if label not in LABELS:
            raise ValueError(
                f"Unknown label {label} in {record['meeting_id']}"
            )

        if not isinstance(start, int) or not isinstance(end, int):
            raise ValueError(
                f"Invalid offsets in {record['meeting_id']}"
            )

        if start < 0 or end <= start or end > len(transcript):
            raise ValueError(
                f"Invalid span boundaries in {record['meeting_id']}"
            )

        actual_text = transcript[start:end]

        if actual_text != text:
            raise ValueError(
                f"Span text mismatch in {record['meeting_id']}, "
                f"span {span.get('span_id')}"
            )

        prepared_spans.append({
            "meeting_id": record["meeting_id"],
            "source_file": record["source_file"],
            "meeting_date": record["meeting_date"],
            "turn_id": span["turn_id"],
            "speaker": span["speaker"],
            "start": start,
            "end": end,
            "text": text,
            "label": label,
            "span_id": span["span_id"]
        })

    return transcript, prepared_spans


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    summary = {}
    label_counts = Counter()

    for split in SPLITS:
        input_path = DATA_DIR / f"{split}.jsonl"

        if not input_path.exists():
            raise FileNotFoundError(input_path)

        meetings = load_jsonl(input_path)
        all_spans = []

        for meeting in meetings:
            transcript, spans = validate_meeting(
                meeting,
                split
            )

            all_spans.extend(spans)

        output_path = OUTPUT_DIR / f"{split}_prepared.jsonl"

        with output_path.open(
            "w",
            encoding="utf-8"
        ) as file:
            for span in all_spans:
                file.write(
                    json.dumps(span, ensure_ascii=False) + "\n"
                )

        label_counts.update(
            span["label"] for span in all_spans
        )

        summary[split] = {
            "meetings": len(meetings),
            "spans": len(all_spans),
            "output": str(output_path.relative_to(ROOT))
        }

        print(
            f"{split}: {len(meetings)} meetings, "
            f"{len(all_spans)} validated spans"
        )

    report = {
        "role_labels": LABELS,
        "total_labels": len(LABELS),
        "splits": summary,
        "label_distribution": dict(sorted(label_counts.items())),
        "total_spans": sum(label_counts.values())
    }

    report_path = OUTPUT_DIR / "data_validation_report.json"

    report_path.write_text(
        json.dumps(report, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )

    print("\nDATA PREPARATION COMPLETED")
    print(json.dumps(report, indent=4, ensure_ascii=False))


if __name__ == "__main__":
    main()
