
import json
from pathlib import Path
from collections import defaultdict


ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "outputs" / "task4"

SPLITS = ["train", "dev"]
CONTEXT_TURNS = 2


def load_jsonl(path):
    records = []

    with path.open("r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                records.append(json.loads(line))

    return records


def prepare_split(split):
    source_file = DATA_DIR / f"{split}_prepared.jsonl"
    output_file = DATA_DIR / f"{split}_contextual.jsonl"

    records = load_jsonl(source_file)

    meetings = defaultdict(list)

    for record in records:
        meetings[record["meeting_id"]].append(record)

    output_rows = []

    for meeting_id, spans in meetings.items():

        spans.sort(key=lambda item: item["start"])

        for index, span in enumerate(spans):

            start = max(0, index - CONTEXT_TURNS)
            end = min(len(spans), index + CONTEXT_TURNS + 1)

            context_parts = []

            for position in range(start, end):
                nearby = spans[position]

                context_parts.append(
                    f'{nearby["speaker"]}: {nearby["text"]}'
                )

            output_rows.append({
                "meeting_id": meeting_id,
                "span_id": span["span_id"],
                "turn_id": span["turn_id"],
                "speaker": span["speaker"],
                "text": span["text"],
                "context": " ".join(context_parts),
                "label": span["label"]
            })

    with output_file.open("w", encoding="utf-8") as file:
        for row in output_rows:
            file.write(
                json.dumps(row, ensure_ascii=False) + "\n"
            )

    print(split, "spans prepared:", len(output_rows))
    print("Meetings:", len(meetings))
    print("Saved:", output_file)


def main():
    for split in SPLITS:
        prepare_split(split)


if __name__ == "__main__":
    main()

