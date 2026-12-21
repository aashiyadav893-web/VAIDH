
import json
from pathlib import Path

from modules.hybrid_retriever import HybridRetriever
from modules.knowledge_graph import build_legal_graph

QUERY_FILE = Path("data/evaluation/retrieval_queries.jsonl")
REFERENCE_FILE = Path("data/evaluation/retrieval_reference_passages.jsonl")
CORPUS_FILE = Path("data/clean_corpus/documents.jsonl")

TEST_QUERIES = ["Q01", "Q06", "Q09"]


def load_jsonl(path):
    with open(path, encoding="utf-8") as file:
        return [json.loads(line) for line in file if line.strip()]


def calculate_metrics(results, relevant_ids):
    retrieved = [item["document_id"] for item in results[:5]]

    if not relevant_ids:
        return 0.0, 0.0

    recall = len(set(retrieved) & relevant_ids) / len(relevant_ids)

    mrr = 0.0
    for rank, doc_id in enumerate(retrieved, start=1):
        if doc_id in relevant_ids:
            mrr = 1 / rank
            break

    return recall, mrr


def matches_filters(doc, filters):
    if filters.get("court") and doc.get("court") != filters["court"]:
        return False

    if filters.get("document_type"):
        if doc.get("document_type") != filters["document_type"]:
            return False

    date = doc.get("decision_date")

    if filters.get("decision_date_from"):
        if not date or date < filters["decision_date_from"]:
            return False

    if filters.get("decision_date_to"):
        if not date or date > filters["decision_date_to"]:
            return False

    return True


def graph_expand(results, graph, documents, filters):
    expanded = list(results)
    existing_ids = {item["document_id"] for item in expanded}

    for result in results:
        source = result["document_id"]

        if source not in graph:
            continue

        for node in graph.nodes:
            if graph.nodes[node].get("node_type") != "statutory_extract":
                continue

            if node in existing_ids:
                continue

            try:
                path = __import__("networkx").shortest_path(
                    graph, source, node
                )
            except Exception:
                continue

            if len(path) > 3:
                continue

            doc = documents.get(node)

            if not doc or not matches_filters(doc, filters):
                continue

            expanded.append({
                "document_id": node,
                "score": 0.0,
                "text": doc["text"][:500],
                "document_type": doc.get("document_type"),
                "court": doc.get("court"),
                "decision_date": doc.get("decision_date"),
                "graph_path": path
            })

            existing_ids.add(node)

    return expanded[:5]


def main():
    queries = load_jsonl(QUERY_FILE)
    references = load_jsonl(REFERENCE_FILE)
    corpus = load_jsonl(CORPUS_FILE)

    query_map = {item["query_id"]: item for item in queries}

    reference_map = {
        item["query_id"]: {
            passage["document_id"]
            for passage in item.get("relevant_passages", [])
        }
        for item in references
    }

    documents = {
        doc["document_id"]: doc
        for doc in corpus
    }

    retriever = HybridRetriever()
    graph_builder = build_legal_graph()
    graph = graph_builder.graph

    totals = {
        "Graph OFF": {"recall": 0, "mrr": 0},
        "Graph ON": {"recall": 0, "mrr": 0}
    }

    print("\nGRAPH RETRIEVAL COMPARISON")
    print("=" * 55)

    for query_id in TEST_QUERIES:
        query = query_map[query_id]

        filters = {
            key: query[key]
            for key in [
                "court",
                "decision_date_from",
                "decision_date_to",
                "document_type"
            ]
            if query.get(key) is not None
        }

        base_results = retriever.search(
            query["question"],
            top_k=5,
            filters=filters
        )

        graph_results = graph_expand(
            base_results,
            graph,
            documents,
            filters
        )

        relevant_ids = reference_map.get(query_id, set())

        print("\n", query_id, "-", query["question"])

        for name, results in [
            ("Graph OFF", base_results),
            ("Graph ON", graph_results)
        ]:
            recall, mrr = calculate_metrics(results, relevant_ids)

            totals[name]["recall"] += recall
            totals[name]["mrr"] += mrr

            print(
                name,
                "| Recall@5:", round(recall, 3),
                "| MRR@5:", round(mrr, 3)
            )

            print(
                "Retrieved:",
                [item["document_id"] for item in results[:5]]
            )

    print("\nFINAL COMPARISON")
    print("-" * 55)

    for name, values in totals.items():
        print(
            name,
            "| Average Recall@5:", round(values["recall"] / 3, 3),
            "| Average MRR@5:", round(values["mrr"] / 3, 3)
        )

    print("\nGraph retrieval evaluation completed.")


if __name__ == "__main__":
    main()
