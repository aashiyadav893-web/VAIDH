
import json
import csv
import random
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data" / "task3"
OUTPUT_FILE = DATA_DIR / "dev_pair_review.csv"

random.seed(42)


def load_jsonl(path):
    with path.open("r", encoding="utf-8") as file:
        return [json.loads(line) for line in file if line.strip()]


def main():
    passages = load_jsonl(DATA_DIR / "dev_passages.jsonl")

    families = defaultdict(list)

    for passage in passages:
        families[passage["case_family_id"]].append(passage)

    eligible = [
        (family_id, items)
        for family_id, items in families.items()
        if len(items) >= 6
    ]

    eligible.sort(key=lambda item: item[0])

    if len(eligible) < 2:
        raise ValueError("At least two eligible dev families are required.")

    selected = random.sample(eligible, 2)

    rows = []
    question_number = 1

    for family_number, (family_id, items) in enumerate(selected):
        items = sorted(items, key=lambda x: x["start_offset"])

        question_count = 2 if family_number == 0 else 1

        for _ in range(question_count):
            question_id = f"DEV_Q{question_number}"

            chosen = random.sample(items, 2)

            for passage in chosen:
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

            question_number += 1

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

    print("DEV VALIDATION WORKSHEET CREATED")
    print(f"Validation families: {len(selected)}")
    print(f"Validation questions: {question_number - 1}")
    print(f"Passage rows: {len(rows)}")
    print(f"Output: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
