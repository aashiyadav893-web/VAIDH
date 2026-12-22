
import csv
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data" / "task3"

TRAIN_FILE = DATA_DIR / "pair_review.csv"
DEV_FILE = DATA_DIR / "dev_pair_review.csv"

REQUIRED = [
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


def load_csv(path):
    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")

    with path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)

        if not reader.fieldnames:
            raise ValueError(f"Missing CSV header: {path.name}")

        missing = set(REQUIRED) - set(reader.fieldnames)

        if missing:
            raise ValueError(f"Missing columns: {sorted(missing)}")

        rows = list(reader)

    return rows


def validate_file(path, minimum_rows, minimum_questions, minimum_families):
    rows = load_csv(path)

    if len(rows) < minimum_rows:
        raise ValueError(
            f"{path.name}: Expected at least {minimum_rows} rows, "
            f"found {len(rows)}."
        )

    questions = defaultdict(list)
    families = set()
    checked = 0
    unchecked = 0

    for row in rows:
        for column in REQUIRED:
            if not (row.get(column) or "").strip():
                raise ValueError(
                    f"Blank {column} in {path.name}, "
                    f"passage {row.get('passage_id')}."
                )

        if row["label"].strip() not in ("0", "1"):
            raise ValueError(f"Invalid label: {row['passage_id']}")

        try:
            start = int(row["start_offset"])
            end = int(row["end_offset"])
        except ValueError:
            raise ValueError(f"Invalid offsets: {row['passage_id']}")

        if start < 0 or end <= start:
            raise ValueError(f"Invalid offset range: {row['passage_id']}")

        status = row["review_status"].strip().upper()

        if status == "CHECKED":
            checked += 1
        elif status == "NOT_CHECKED":
            unchecked += 1
        else:
            raise ValueError(
                f"Invalid review status in {row['passage_id']}: {status}"
            )

        questions[row["question_id"].strip()].append(row)
        families.add(row["case_family_id"].strip())

    if len(questions) < minimum_questions:
        raise ValueError("Insufficient distinct questions.")

    if len(families) < minimum_families:
        raise ValueError("Insufficient distinct case families.")

    for question_id, question_rows in questions.items():
        labels = {r["label"].strip() for r in question_rows}

        if labels != {"0", "1"}:
            raise ValueError(
                f"{question_id} must contain both labels 0 and 1."
            )

        texts = {r["question"].strip() for r in question_rows}

        if len(texts) != 1:
            raise ValueError(
                f"Inconsistent question text: {question_id}"
            )

    print(f"\n{path.name}: STRUCTURE PASS")
    print(f"Rows: {len(rows)}")
    print(f"Questions: {len(questions)}")
    print(f"Case families: {len(families)}")
    print(f"Positive pairs: {sum(r['label'] == '1' for r in rows)}")
    print(f"Negative pairs: {sum(r['label'] == '0' for r in rows)}")
    print(f"Checked: {checked}")
    print(f"Not checked: {unchecked}")

    return families


def main():
    train_families = validate_file(
        TRAIN_FILE, 60, 10, 5
    )

    dev_families = validate_file(
        DEV_FILE, 6, 3, 2
    )

    overlap = train_families.intersection(dev_families)

    if overlap:
        raise ValueError(
            f"Training and validation family overlap: {overlap}"
        )

    print("\nTraining/validation family separation: PASS")
    print("ALL STRUCTURAL CHECKS PASSED.")
    print("Human label verification is a separate requirement.")


if __name__ == "__main__":
    main()

