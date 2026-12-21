
import re

from modules.hybrid_retriever import HybridRetriever
from modules.citation_manager import load_corpus, create_citation, format_citation


def tokenize(text):
    return set(re.findall(r"\b[a-zA-Z0-9]+\b", text.lower()))


def split_sentences(text):
    return [
        sentence.strip()
        for sentence in re.split(r"(?<=[.!?])\s+", text)
        if len(sentence.strip()) > 30
    ]


def sentence_score(sentence, query):
    query_words = tokenize(query)
    sentence_words = tokenize(sentence)

    if not query_words:
        return 0

    return len(query_words & sentence_words) / len(query_words)


def find_evidence(results, query):
    supporting = []
    limiting = []

    limitation_terms = {
        "however", "unless", "not", "cannot", "but",
        "provided", "subject", "exception", "only"
    }

    for result in results:
        for sentence in split_sentences(result["text"]):
            score = sentence_score(sentence, query)

            if score < 0.15:
                continue

            evidence = {
                "sentence": sentence,
                "document_id": result["document_id"],
                "score": score
            }

            if tokenize(sentence) & limitation_terms:
                limiting.append(evidence)
            else:
                supporting.append(evidence)

    supporting.sort(key=lambda item: item["score"], reverse=True)
    limiting.sort(key=lambda item: item["score"], reverse=True)

    return supporting, limiting


def print_evidence(items, documents):
    if not items:
        print("No sufficiently relevant evidence identified.")
        return

    for item in items:
        citation = create_citation(
            item["document_id"],
            documents
        )

        print("\n" + item["sentence"])
        print("Citation:", format_citation(citation))


def main():
    print("\nVAIDH - EVIDENCE-BASED LEGAL ANSWER")
    print("=" * 55)

    question = input("\nEnter your legal question: ").strip()

    if not question:
        print("Question cannot be empty.")
        return

    retriever = HybridRetriever()
    documents = load_corpus()

    print("\nRetrieving legal passages...")

    results = retriever.search(question, top_k=5)

    if not results:
        print("Insufficient sources to answer this question.")
        return

    supporting, limiting = find_evidence(results, question)

    print("\nANSWER")
    print("-" * 55)

    if not supporting:
        print("The retrieved passages do not provide enough")
        print("direct evidence to formulate an answer.")
    else:
        for item in supporting[:3]:
            citation = create_citation(
                item["document_id"],
                documents
            )

            print("\n" + item["sentence"])
            print("[Source:", format_citation(citation) + "]")

    print("\nSUPPORTING EVIDENCE")
    print("-" * 55)
    print_evidence(supporting[:3], documents)

    print("\nPOTENTIAL LIMITATIONS OR COUNTER-EVIDENCE")
    print("-" * 55)
    print_evidence(limiting[:3], documents)

    print("\nIMPORTANT LIMITATIONS")
    print("-" * 55)
    print("1. Citations identify source documents, not verified page numbers.")
    print("2. Sentence relevance uses keyword overlap.")
    print("3. Limiting evidence is identified using basic keywords.")
    print("4. This system does not establish legal conclusions.")

    print("\nAnswer generation completed.")


if __name__ == "__main__":
    main()
