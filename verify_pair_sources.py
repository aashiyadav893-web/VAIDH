import csv
import json
import re
from pathlib import Path

CORPUS_FILE = Path("data/clean_corpus/documents.jsonl")

PAIR_FILES = [
    Path("data/task3/pair_review.csv"),
    Path("data/task3/dev_pair_review.csv"),
]


def normalize(text):
    return re.sub(r"\s+", " ", text).strip()


def load_documents():
    documents = {}

    with open(CORPUS_FILE, "r", encoding="utf-8") as file:
        for line in file:
            doc = json.loads(line)
            documents[doc["document_id"]] = doc

    return documents


def verify_file(path, documents):
    passed = 0
    failed = 0
    errors = []

    with open(path, "r", encoding="utf-8-sig", newline="") as file:
        rows = csv.DictReader(file)

        for row_number, row in enumerate(rows, start=2):
            doc_id = row["document_id"]

            if doc_id not in documents:
                failed += 1
                errors.append(f"Row {row_number}: document not found: {doc_id}")
                continue

            document = documents[doc_id]

            try:
                start = int(row["start_offset"])
                end = int(row["end_offset"])
            except (ValueError, TypeError):
                failed += 1
                errors.append(f"Row {row_number}: invalid offsets")
                continue

            source_text = document["text"]

            if start < 0 or end <= start or end > len(source_text):
                failed += 1
                errors.append(f"Row {row_number}: offsets outside source document")
                continue

            extracted = source_text[start:end]

            if normalize(extracted) != normalize(row["passage"]):
                failed += 1
                errors.append(f"Row {row_number}: passage does not match source text")
                continue

            if row.get("case_family_id") and row["case_family_id"] != document["case_family_id"]:
                failed += 1
                errors.append(f"Row {row_number}: case family mismatch")
                continue

            passed += 1

    print(f"\n{path.name}")
    print(f"Verified passages: {passed}")
    print(f"Failed passages: {failed}")

    for error in errors[:10]:
        print("ERROR:", error)

    return failed == 0


def main():
    documents = load_documents()
    print("Source documents loaded:", len(documents))

    results = [
        verify_file(path, documents)
        for path in PAIR_FILES
    ]

    if all(results):
        print("\nSOURCE INTEGRITY: PASS")
    else:
        print("\nSOURCE INTEGRITY: FAIL")


if __name__ == "__main__":
    main()