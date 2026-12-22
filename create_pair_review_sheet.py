
import json
import csv
import random
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data" / "task3"
OUTPUT_FILE = DATA_DIR / "pair_review.csv"

random.seed(42)


def load_jsonl(path):
    with path.open("r", encoding="utf-8") as file:
        return [json.loads(line) for line in file if line.strip()]


def main():
    passages = load_jsonl(DATA_DIR / "train_passages.jsonl")

    families = defaultdict(list)

    for passage in passages:
        families[passage["case_family_id"]].append(passage)

    eligible = [
        (family_id, items)
        for family_id, items in families.items()
        if len(items) >= 12
    ]

    eligible.sort(key=lambda item: item[0])

    if len(eligible) < 5:
        raise ValueError("Fewer than five eligible training families found.")

    selected = random.sample(eligible, 5)

    rows = []

    for family_number, (family_id, items) in enumerate(selected, 1):
        items = sorted(items, key=lambda x: x["start_offset"])

        selected_passages = random.sample(items, 12)

        for question_number in range(1, 3):
            question_id = f"F{family_number}_Q{question_number}"

            for passage_number, passage in enumerate(
                selected_passages[:6], 1
            ):
                rows.append({
                    "question_id": question_id,
                    "question": "",
                    "case_family_id": family_id,
                    "passage_id": passage["passage_id"],
                    "document_id": passage["document_id"],
                    "start_offset": passage["start_offset"],
                    "end_offset": passage["end_offset"],
                    "passage": passage["passage"],
                    "label": "",
                    "reason": "",
                    "review_status": "NOT_CHECKED"
                })

    fields = [
        "question_id",
        "question",
        "case_family_id",
        "passage_id",
        "document_id",
        "start_offset",
        "end_offset",
        "passage",
        "label",
        "reason",
        "review_status"
    ]

    with OUTPUT_FILE.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    print("PAIR REVIEW WORKSHEET CREATED")
    print(f"Selected training families: {len(selected)}")
    print(f"Question IDs: {len(selected) * 2}")
    print(f"Passage rows: {len(rows)}")
    print(f"Output: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
