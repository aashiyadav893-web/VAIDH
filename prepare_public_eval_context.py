
import json
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "outputs" / "task4"

INPUT_FILE = DATA_DIR / "public_eval_prepared.jsonl"
OUTPUT_FILE = DATA_DIR / "public_eval_contextual.jsonl"

CONTEXT_TURNS = 2


def main():
    records = []

    with INPUT_FILE.open("r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                records.append(json.loads(line))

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
                **span,
                "context": " ".join(context_parts)
            })

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        for row in output_rows:
            file.write(json.dumps(row, ensure_ascii=False) + "\n")

    print("Public evaluation meetings:", len(meetings))
    print("Public evaluation spans:", len(output_rows))
    print("Saved:", OUTPUT_FILE)


if __name__ == "__main__":
    main()
