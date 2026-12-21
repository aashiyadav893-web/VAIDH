
import json
from pathlib import Path

from modules.hybrid_retriever import HybridRetriever


QUERY_FILE = Path("data/evaluation/retrieval_queries.jsonl")
REFERENCE_FILE = Path("data/evaluation/retrieval_reference_passages.jsonl")
OUTPUT_DIR = Path("outputs")


def load_jsonl(path):
    with open(path, encoding="utf-8") as file:
        return [json.loads(line) for line in file if line.strip()]


def calculate_metrics(results, relevant_ids):
    retrieved_ids = [
        result["document_id"] for result in results[:5]
    ]

    if not relevant_ids:
        return None, None

    recall = (
        len(set(retrieved_ids) & relevant_ids)
        / len(relevant_ids)
    )

    reciprocal_rank = 0.0

    for rank, doc_id in enumerate(retrieved_ids, start=1):
        if doc_id in relevant_ids:
            reciprocal_rank = 1 / rank
            break

    return recall, reciprocal_rank


def main():
    queries = load_jsonl(QUERY_FILE)
    references = load_jsonl(REFERENCE_FILE)

    reference_map = {
        item["query_id"]: {
            passage["document_id"]
            for passage in item.get("relevant_passages", [])
        }
        for item in references
    }

    print("Loading retrieval systems...")

    hybrid = HybridRetriever()

    methods = {
        "Sparse BM25": hybrid.bm25,
        "Dense": hybrid.dense,
        "Hybrid": hybrid
    }

    all_results = []
    summary = {}

    for method_name, retriever in methods.items():
        total_recall = 0
        total_mrr = 0
        evaluated_count = 0

        print(f"\nEvaluating {method_name}...")

        for query_data in queries:
            query_id = query_data["query_id"]
            question = query_data["question"]

            filters = {
                key: query_data[key]
                for key in [
                    "court",
                    "decision_date_from",
                    "decision_date_to",
                    "document_type"
                ]
                if query_data.get(key) is not None
            }

            results = retriever.search(
                question,
                top_k=5,
                filters=filters
            )

            relevant_ids = reference_map.get(query_id, set())

            recall, mrr = calculate_metrics(
                results, relevant_ids
            )

            if recall is not None:
                total_recall += recall
                total_mrr += mrr
                evaluated_count += 1

            all_results.append({
                "method": method_name,
                "query_id": query_id,
                "question": question,
                "filters": filters,
                "recall_at_5": recall,
                "mrr_at_5": mrr,
                "retrieved_document_ids": [
                    result["document_id"] for result in results
                ]
            })

            print(
                query_id,
                "| Recall@5:", recall,
                "| MRR@5:", mrr
            )

        summary[method_name] = {
            "Recall@5": (
                total_recall / evaluated_count
                if evaluated_count else None
            ),
            "MRR@5": (
                total_mrr / evaluated_count
                if evaluated_count else None
            ),
            "evaluated_queries": evaluated_count
        }

    OUTPUT_DIR.mkdir(exist_ok=True)

    with open(
        OUTPUT_DIR / "retrieval_evaluation_details.json",
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(all_results, file, indent=2)

    with open(
        OUTPUT_DIR / "retrieval_evaluation_summary.json",
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(summary, file, indent=2)

    print("\nFINAL COMPARISON")
    print("-" * 55)

    for method, metrics in summary.items():
        print(
            method,
            "| Recall@5:", metrics["Recall@5"],
            "| MRR@5:", metrics["MRR@5"]
        )

    print("\nEvaluation files saved in outputs/")


if __name__ == "__main__":
    main()
