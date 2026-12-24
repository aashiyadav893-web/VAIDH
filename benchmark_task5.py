
import json
import time
import statistics
import threading
import psutil
from pathlib import Path

from modules.hybrid_retriever_before import (
    HybridRetriever as BaselineRetriever
)
from modules.hybrid_retriever import (
    HybridRetriever as OptimizedRetriever
)

QUERY_FILE = Path("data/evaluation/retrieval_queries.jsonl")
REFERENCE_FILE = Path("data/evaluation/retrieval_reference_passages.jsonl")
OUTPUT_DIR = Path("outputs/task5")
REPEATS = 3


def load_jsonl(path):
    with open(path, encoding="utf-8") as file:
        return [json.loads(line) for line in file if line.strip()]


def calculate_metrics(results, relevant_ids):
    retrieved = [item["document_id"] for item in results[:5]]

    if not relevant_ids:
        return None, None

    recall = len(set(retrieved) & relevant_ids) / len(relevant_ids)

    mrr = 0.0
    for rank, doc_id in enumerate(retrieved, start=1):
        if doc_id in relevant_ids:
            mrr = 1 / rank
            break

    return recall, mrr


def measure_memory(retriever, query, filters):
    process = psutil.Process()
    peak = [process.memory_info().rss]

    running = [True]

    def monitor():
        while running[0]:
            peak[0] = max(peak[0], process.memory_info().rss)
            time.sleep(0.01)

    thread = threading.Thread(target=monitor)
    thread.start()

    try:
        results = retriever.search(
            query, top_k=5, filters=filters
        )
    finally:
        running[0] = False
        thread.join()

    peak[0] = max(peak[0], process.memory_info().rss)

    return results, peak[0] / (1024 * 1024)


def evaluate(name, retriever, queries, reference_map):
    records = []
    latencies = []
    memory_values = []

    for item in queries:
        filters = {
            key: item[key]
            for key in [
                "court",
                "decision_date_from",
                "decision_date_to",
                "document_type"
            ]
            if item.get(key) is not None
        }

        timings = []

        for _ in range(REPEATS):
            start = time.perf_counter()

            results, memory_mb = measure_memory(
                retriever, item["question"], filters
            )

            timings.append(
                (time.perf_counter() - start) * 1000
            )

        relevant = reference_map.get(item["query_id"], set())
        recall, mrr = calculate_metrics(results, relevant)

        latency = statistics.median(timings)
        latencies.append(latency)
        memory_values.append(memory_mb)

        records.append({
            "query_id": item["query_id"],
            "recall_at_5": recall,
            "mrr_at_5": mrr,
            "latency_ms_median": latency,
            "peak_process_ram_mb": memory_mb,
            "retrieved_document_ids": [
                result["document_id"] for result in results
            ]
        })

        print(
            name, item["query_id"],
            "| Recall:", recall,
            "| MRR:", mrr,
            "| Median ms:", round(latency, 2),
            "| RAM MB:", round(memory_mb, 2)
        )

    valid = [r for r in records if r["recall_at_5"] is not None]

    return {
        "method": name,
        "queries": records,
        "summary": {
            "evaluated_queries": len(valid),
            "recall_at_5": (
                statistics.mean(r["recall_at_5"] for r in valid)
                if valid else None
            ),
            "mrr_at_5": (
                statistics.mean(r["mrr_at_5"] for r in valid)
                if valid else None
            ),
            "median_latency_ms": statistics.median(latencies),
            "average_peak_process_ram_mb": statistics.mean(memory_values),
            "repeats_per_query": REPEATS
        }
    }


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

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("Loading baseline retriever...")
    baseline = BaselineRetriever()

    print("\nLoading optimized retriever...")
    optimized = OptimizedRetriever()

    baseline_result = evaluate(
        "Baseline", baseline, queries, reference_map
    )

    optimized_result = evaluate(
        "Optimized", optimized, queries, reference_map
    )

    report = {
        "benchmark": "Task 5 hybrid retrieval comparison",
        "corpus": "data/clean_corpus/documents.jsonl",
        "query_count": len(queries),
        "repeats_per_query": REPEATS,
        "baseline": baseline_result,
        "optimized": optimized_result
    }

    output_file = OUTPUT_DIR / "performance_benchmark.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=2)

    print("\nBENCHMARK SAVED:", output_file)
    print("\nBASELINE:", baseline_result["summary"])
    print("\nOPTIMIZED:", optimized_result["summary"])


if __name__ == "__main__":
    main()
