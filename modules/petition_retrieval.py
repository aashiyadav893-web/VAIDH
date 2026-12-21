
from pathlib import Path

from modules.document_processor import extract_pdf_text
from modules.hybrid_retriever import HybridRetriever

PETITION_PATH = Path("data/matters/matter-a/petition.pdf")


def main():
    print("\nVAIDH - PETITION-BASED LEGAL RETRIEVAL")
    print("=" * 55)

    if not PETITION_PATH.exists():
        print("Petition file not found:", PETITION_PATH)
        return

    print("\nExtracting petition text...")

    extracted_pages = extract_pdf_text(
        PETITION_PATH,
        language="en"
    )

    petition_text = "\n".join(
        page["text"] for page in extracted_pages
    )

    if not petition_text.strip():
        print("Could not extract text from petition.")
        return

    print("Pages extracted:", len(extracted_pages))
    print(
        "Extraction methods:",
        sorted(set(page["method"] for page in extracted_pages))
    )
    print("Extracted characters:", len(petition_text))

    print("\nPETITION TEXT PREVIEW")
    print("-" * 55)
    print(petition_text[:1500])

    print("\nEnter a legal question based on the petition.")
    question = input("\nQuestion: ").strip()

    if not question:
        print("Question cannot be empty.")
        return

    print("\nSearching the public legal library...")

    retriever = HybridRetriever()
    results = retriever.search(
        question,
        top_k=5
    )

    if not results:
        print("No relevant public legal documents found.")
        return

    print("\nRETRIEVED PUBLIC LEGAL SOURCES")
    print("=" * 55)

    for result in results:
        print("\nRank:", result["rank"])
        print("Document ID:", result["document_id"])
        print("Score:", round(result["score"], 5))
        print("\nRetrieved passage:")
        print(result["text"][:1500])
        print("-" * 55)

    print("\nPetition-based retrieval completed.")
    print("The petition was used as a private input source.")
    print("Retrieved results came from the public legal corpus.")


if __name__ == "__main__":
    main()
