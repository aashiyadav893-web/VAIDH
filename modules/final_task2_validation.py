
import json
from pathlib import Path

from modules.knowledge_graph import build_legal_graph

CORPUS = Path("data/clean_corpus/documents.jsonl")
QUERIES = Path("data/evaluation/retrieval_queries.jsonl")
REFERENCES = Path("data/evaluation/retrieval_reference_passages.jsonl")

OUTPUTS = [
    Path("outputs/retrieval_evaluation_summary.json"),
    Path("outputs/retrieval_evaluation_details.json"),
    Path("outputs/legal_knowledge_graph.graphml")
]


def load_jsonl(path):
    with open(path, encoding="utf-8") as file:
        return [json.loads(line) for line in file if line.strip()]


def check_file(path):
    status = path.exists()
    print(("PASS" if status else "FAIL"), "-", path)
    return status


def main():
    print("\nVAIDH - TASK 2 FINAL VALIDATION")
    print("=" * 55)

    checks = []

    print("\n1. DATASET")
    documents = load_jsonl(CORPUS)
    queries = load_jsonl(QUERIES)
    references = load_jsonl(REFERENCES)

    print("Corpus documents:", len(documents))
    print("Evaluation queries:", len(queries))
    print("Reference query records:", len(references))

    checks.append(len(documents) == 244)
    checks.append(len(queries) == 10)
    checks.append(len(references) == 10)

    print("\n2. RETRIEVAL OUTPUT FILES")

    for path in OUTPUTS[:2]:
        checks.append(check_file(path))

    print("\n3. KNOWLEDGE GRAPH")

    graph_builder = build_legal_graph()
    graph = graph_builder.graph

    document_nodes = [
        node for node, data in graph.nodes(data=True)
        if data.get("node_type") in ["judgment", "statutory_extract"]
    ]

    section_nodes = [
        node for node, data in graph.nodes(data=True)
        if data.get("node_type") == "legal_section"
    ]

    evidence_edges = [
        (source, target)
        for source, target, data in graph.edges(data=True)
        if data.get("evidence")
    ]

    print("Document nodes:", len(document_nodes))
    print("Legal section nodes:", len(section_nodes))
    print("Edges with evidence:", len(evidence_edges))
    print("Total edges:", graph.number_of_edges())

    checks.append(10 <= len(document_nodes) <= 15)
    checks.append(len(section_nodes) > 0)
    checks.append(len(evidence_edges) == graph.number_of_edges())

    print("\n4. REQUIRED MODULES")

    modules = [
        "modules/bm25_retriever.py",
        "modules/dense_retriever.py",
        "modules/hybrid_retriever.py",
        "modules/knowledge_graph.py",
        "modules/petition_retrieval.py",
        "modules/legal_answer.py",
        "modules/citation_manager.py"
    ]

    for module in modules:
        checks.append(check_file(Path(module)))

    print("\n5. GRAPH OUTPUT")

    checks.append(check_file(OUTPUTS[2]))

    passed = sum(checks)
    total = len(checks)

    print("\n" + "=" * 55)
    print("VALIDATION SUMMARY")
    print("Passed:", passed)
    print("Total checks:", total)
    print("Failed:", total - passed)

    if passed == total:
        print("\nAll structural checks passed.")
    else:
        print("\nSome checks need attention before Task 2 is complete.")


if __name__ == "__main__":
    main()
