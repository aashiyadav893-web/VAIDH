import json
from pathlib import Path

SELECTED_DOCUMENTS = [
    "sc-ab2a746e4d3deaf9",
    "sc-abaf0e20b5b849c1",
    "sc-d49d61fc4803b680",
    "sc-f779aac6b4d00d4a",
    "sc-d23901aaee6e01cd",
    "sc-e29c5c3c6a6d49ea",
    "statute-contract-extract",
    "statute-arbitration-extract",
    "statute-limitation-extract"
]

path = Path("data/clean_corpus/documents.jsonl")

with open(path, encoding="utf-8") as file:
    documents = [json.loads(line) for line in file if line.strip()]

for doc in documents:
    if doc["document_id"] in SELECTED_DOCUMENTS:
        print("\n" + "=" * 70)
        print("ID:", doc["document_id"])
        print("TITLE:", doc["title"])
        print("TYPE:", doc["document_type"])
        print("TEXT:")
        print(doc["text"][:2500])
