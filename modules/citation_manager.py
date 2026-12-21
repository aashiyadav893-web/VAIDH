
import json
from pathlib import Path

CORPUS_PATH = Path("data/clean_corpus/documents.jsonl")


def load_corpus():
    documents = {}

    with open(CORPUS_PATH, encoding="utf-8") as file:
        for line in file:
            if line.strip():
                document = json.loads(line)
                documents[document["document_id"]] = document

    return documents


def create_citation(document_id, documents, passage_number=None):
    document = documents.get(document_id)

    if not document:
        return {
            "document_id": document_id,
            "citation": "Source metadata unavailable"
        }

    citation = {
        "document_id": document_id,
        "title": document.get("title", "Title unavailable"),
        "court": document.get("court") or "Not recorded",
        "decision_date": document.get("decision_date") or "Not recorded",
        "document_type": document.get("document_type", "Not recorded"),
        "passage_number": passage_number,
        "page_number": None
    }

    return citation


def format_citation(citation):
    text = (
        f"{citation['title']}, "
        f"{citation['court']}, "
        f"Decision date: {citation['decision_date']}, "
        f"Document ID: {citation['document_id']}"
    )

    if citation.get("page_number") is not None:
        text += f", Page: {citation['page_number']}"

    elif citation.get("passage_number") is not None:
        text += f", Passage: {citation['passage_number']}"

    return text


if __name__ == "__main__":
    documents = load_corpus()

    print("\nCITATION MANAGER TEST")
    print("=" * 50)

    first_document = next(iter(documents.values()))

    citation = create_citation(
        first_document["document_id"],
        documents,
        passage_number=0
    )

    print(format_citation(citation))
