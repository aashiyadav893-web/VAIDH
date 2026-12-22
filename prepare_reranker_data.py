
import json
import re
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data" / "clean_corpus"
OUTPUT_DIR = ROOT / "data" / "task3"

WINDOW_SIZE = 120
OVERLAP = 30


def load_documents():
    possible_files = [
        DATA_DIR / "documents.jsonl",
        DATA_DIR / "documents.json"
    ]

    for path in possible_files:
        if not path.exists():
            continue

        content = path.read_text(encoding="utf-8").strip()

        if not content:
            raise ValueError(f"{path} is empty.")

        try:
            data = json.loads(content)
            if isinstance(data, list):
                return data
            if isinstance(data, dict):
                return [data]
        except json.JSONDecodeError:
            return [
                json.loads(line)
                for line in content.splitlines()
                if line.strip()
            ]

    raise FileNotFoundError("Could not find documents.json or documents.jsonl.")


def load_splits():
    path = DATA_DIR / "splits.jsonl"

    if not path.exists():
        raise FileNotFoundError("splits.jsonl not found.")

    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def create_passages(document, split):
    text = document.get("text", "")

    if not isinstance(text, str) or not text.strip():
        return []

    words = list(re.finditer(r"\S+", text))
    passages = []
    step = WINDOW_SIZE - OVERLAP

    for start in range(0, len(words), step):
        end = min(start + WINDOW_SIZE, len(words))

        if end - start < 30:
            break

        char_start = words[start].start()
        char_end = words[end - 1].end()

        passage_text = text[char_start:char_end]

        passage_id = (
            f"{document['document_id']}:"
            f"{char_start}-{char_end}"
        )

        passages.append({
            "passage_id": passage_id,
            "document_id": document["document_id"],
            "case_family_id": document["case_family_id"],
            "split": split,
            "title": document.get("title", ""),
            "court": document.get("court", ""),
            "language": document.get("language", ""),
            "start_offset": char_start,
            "end_offset": char_end,
            "passage": passage_text
        })

        if end == len(words):
            break

    return passages


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    documents = load_documents()
    split_records = load_splits()

    split_map = {
        row["document_id"]: row
        for row in split_records
    }

    document_map = {
        doc["document_id"]: doc
        for doc in documents
    }

    if len(split_map) != len(split_records):
        raise ValueError("Duplicate document IDs found in split file.")

    missing = set(split_map) - set(document_map)

    if missing:
        raise ValueError(
            f"{len(missing)} split documents are missing from corpus."
        )

    train_passages = []
    dev_passages = []

    for document_id, split_info in split_map.items():
        split = split_info["split"]

        if split not in ("train", "dev"):
            continue

        document = document_map[document_id]

        if document.get("case_family_id") != split_info["case_family_id"]:
            raise ValueError(
                f"Case family mismatch for {document_id}."
            )

        passages = create_passages(document, split)

        if split == "train":
            train_passages.extend(passages)
        else:
            dev_passages.extend(passages)

    train_families = {
        p["case_family_id"] for p in train_passages
    }

    dev_families = {
        p["case_family_id"] for p in dev_passages
    }

    overlap = train_families.intersection(dev_families)

    if overlap:
        raise ValueError(
            f"Train/dev family leakage detected: {len(overlap)} families."
        )

    for filename, records in [
        ("train_passages.jsonl", train_passages),
        ("dev_passages.jsonl", dev_passages)
    ]:
        output_path = OUTPUT_DIR / filename

        with output_path.open("w", encoding="utf-8") as file:
            for record in records:
                file.write(
                    json.dumps(record, ensure_ascii=False) + "\n"
                )

    print("TASK 3 PASSAGE PREPARATION COMPLETE")
    print("-----------------------------------")
    print(f"Corpus documents: {len(documents)}")
    print(f"Train passages: {len(train_passages)}")
    print(f"Train case families: {len(train_families)}")
    print(f"Dev passages: {len(dev_passages)}")
    print(f"Dev case families: {len(dev_families)}")
    print(f"Train/dev family overlap: {len(overlap)}")

    print("\nFiles created:")
    print(OUTPUT_DIR / "train_passages.jsonl")
    print(OUTPUT_DIR / "dev_passages.jsonl")


if __name__ == "__main__":
    main()
