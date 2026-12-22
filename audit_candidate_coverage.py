
import json
from pathlib import Path

from modules.hybrid_retriever import HybridRetriever
from prepare_reranker_data import load_documents
from evaluate_reranker import (
    load_jsonl,
    load_checkpoint,
    build_candidate_pool,
    matches_reference
)


ROOT = Path(__file__).resolve().parent

QUERY_FILE = ROOT / "data/evaluation/retrieval_queries.jsonl"
REFERENCE_FILE = ROOT / "data/evaluation/retrieval_reference_passages.jsonl"

CHECKPOINT_FILE = ROOT / "outputs/task3/final_reranker_full.json"

TOP_DOCUMENTS = 20


def main():

    documents = load_documents()

    document_map = {
        document["document_id"]: document
        for document in documents
    }

    queries = load_jsonl(QUERY_FILE)
    reference_data = load_jsonl(REFERENCE_FILE)

    reference_map = {
        item["query_id"]: item.get("relevant_passages", [])
        for item in reference_data
    }

    model = load_checkpoint(CHECKPOINT_FILE)
    hybrid = HybridRetriever()

    print("\nCANDIDATE COVERAGE AUDIT")
    print("-" * 75)

    total_references = 0
    total_in_documents = 0
    total_in_candidates = 0
    total_in_top5 = 0

    for query_data in queries:

        query_id = query_data["query_id"]
        question = query_data["question"]

        references = reference_map.get(query_id, [])

        filters = {}

        for field in [
            "court",
            "decision_date_from",
            "decision_date_to",
            "document_type"
        ]:
            if query_data.get(field) is not None:
                filters[field] = query_data[field]

        hybrid_results = hybrid.search(
            question,
            top_k=TOP_DOCUMENTS,
            alpha=0.5,
            filters=filters
        )

        hybrid_document_ids = {
            result["document_id"]
            for result in hybrid_results
        }

        candidates = build_candidate_pool(
            question,
            hybrid_results,
            document_map,
            model["idf"]
        )

        top5 = candidates[:5]

        in_documents = 0
        in_candidates = 0
        in_top5 = 0

        for reference in references:

            total_references += 1

            if reference["document_id"] in hybrid_document_ids:
                in_documents += 1
                total_in_documents += 1

            if any(
                matches_reference(candidate, reference)
                for candidate in candidates
            ):
                in_candidates += 1
                total_in_candidates += 1

            if any(
                matches_reference(candidate, reference)
                for candidate in top5
            ):
                in_top5 += 1
                total_in_top5 += 1

        print(f"\n{query_id}")
        print("Reference passages:", len(references))
        print("References in Hybrid documents:", in_documents)
        print("References in candidate pool:", in_candidates)
        print("References in baseline top 5:", in_top5)

    print("\n" + "-" * 75)
    print("TOTAL CANDIDATE COVERAGE")
    print("Total references:", total_references)
    print("In Hybrid documents:", total_in_documents)
    print("In candidate pool:", total_in_candidates)
    print("In baseline top 5:", total_in_top5)

    print("\nAudit completed.")


if __name__ == "__main__":
    main()

