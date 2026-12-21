
import json
from pathlib import Path

from modules.hybrid_retriever import HybridRetriever

CORPUS_FILE = Path("data/clean_corpus/documents.jsonl")


def load_documents():
    documents = {}

    with open(CORPUS_FILE, encoding="utf-8") as file:
        for line in file:
            if line.strip():
                doc = json.loads(line)
                documents[doc["document_id"]] = doc

    return documents


def main():
    print("\nVAIDH - LEGAL LIBRARY SEARCH")
    print("=" * 50)

    question = input("\nEnter your legal question: ").strip()

    if not question:
        print("Question cannot be empty.")
        return

    court = input("Court filter (press Enter to skip): ").strip()
    date_from = input("Decision date from (YYYY-MM-DD, optional): ").strip()
    date_to = input("Decision date to (YYYY-MM-DD, optional): ").strip()
    document_type = input(
        "Document type (judgment/statutory_extract, optional): "
    ).strip()

    filters = {}

    if court:
        filters["court"] = court

    if date_from:
        filters["decision_date_from"] = date_from

    if date_to:
        filters["decision_date_to"] = date_to

    if document_type:
        filters["document_type"] = document_type

    print("\nLoading legal retrieval system...")

    retriever = HybridRetriever()
    documents = load_documents()

    results = retriever.search(
        question,
        top_k=5,
        filters=filters
    )

    print("\nSEARCH RESULTS")
    print("=" * 50)

    if not results:
        print("No matching passages found.")
        print("Try changing the question or removing restrictive filters.")
        return

    for result in results:
        doc = documents.get(result["document_id"], {})

        print("\nRank:", result["rank"])
        print("Document ID:", result["document_id"])
        print("Title:", doc.get("title", "Not available"))
        print("Court:", doc.get("court", "Not recorded"))
        print("Decision date:", doc.get("decision_date", "Not recorded"))
        print("Document type:", doc.get("document_type", "Not recorded"))
        print("Retrieval score:", round(result["score"], 5))

        print("\nRetrieved passage:")
        print(result["text"][:1500])

        print("\n" + "-" * 50)

    print("\nSearch completed.")
    print("Review the passages before drawing a legal conclusion.")


if __name__ == "__main__":
    main()
