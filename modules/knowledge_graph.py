

import json
import re
import networkx as nx
from pathlib import Path
from collections import Counter

from modules.section_extractor import extract_legal_sections

CORPUS_PATH = Path("data/clean_corpus/documents.jsonl")
OUTPUT_PATH = Path("outputs/legal_knowledge_graph.graphml")

SELECTED_DOCUMENTS = [
    "sc-ab2a746e4d3deaf9",
    "sc-abaf0e20b5b849c1",
    "sc-b054af6aaabcea54",
    "sc-b9f78b3e9a415367",
    "sc-d23901aaee6e01cd",
    "sc-d49d61fc4803b680",
    "sc-d5bf9a61399ba918",
    "sc-e29c5c3c6a6d49ea",
    "sc-f28f8bd84b889bdf",
    "sc-f779aac6b4d00d4a",
    "sc-a2ed0c333c005b26",
    "statute-contract-extract",
    "statute-arbitration-extract",
    "statute-limitation-extract"
]

SECTION_ACT_MAPPING = {
    "74": "statute-contract-extract"
}


class LegalKnowledgeGraph:

    def __init__(self):
        self.graph = nx.DiGraph()

    def add_legal_node(self, node_id, node_type, title):
        self.graph.add_node(
            node_id,
            node_type=node_type,
            title=title
        )

    def add_relationship(self, source, target, relation, evidence):
        self.graph.add_edge(
            source,
            target,
            relation=relation,
            evidence=evidence
        )


def load_documents():

    documents = []

    with open(CORPUS_PATH, encoding="utf-8") as file:
        for line in file:
            if line.strip():
                documents.append(json.loads(line))

    return documents


def get_section_number(reference):

    patterns = [
        r"\bsection\s+(\d+[A-Za-z]?)",
        r"\bs\.\s*(\d+[A-Za-z]?)"
    ]

    for pattern in patterns:
        match = re.search(pattern, reference, re.IGNORECASE)

        if match:
            return match.group(1)

    return None


def extract_statutory_evidence(text, section_number):

    pattern = (
        rf"(?im)^\s*{re.escape(section_number)}"
        rf"\.\s*.+"
    )

    match = re.search(pattern, text)

    if not match:
        return None

    start = match.start()
    end = min(len(text), match.end() + 600)

    return text[start:end].strip()


def build_legal_graph():

    graph = LegalKnowledgeGraph()
    documents = load_documents()

    selected = [
        doc for doc in documents
        if doc["document_id"] in SELECTED_DOCUMENTS
    ]

    document_map = {
        doc["document_id"]: doc
        for doc in selected
    }

    for doc in selected:
        graph.add_legal_node(
            doc["document_id"],
            doc["document_type"],
            doc["title"]
        )

    for doc in selected:

        if doc["document_type"] != "judgment":
            continue

        sections = extract_legal_sections(doc["text"])

        for section in sections:

            reference = section["reference"]
            evidence = section["evidence"]

            section_number = get_section_number(reference)

            section_name = (
                f"Section {section_number}"
                if section_number
                else reference
            )

            section_id = (
                doc["document_id"] + "_"
                + re.sub(r"[^a-zA-Z0-9]+", "_", section_name.lower())
            )

            graph.add_legal_node(
                section_id,
                "legal_section",
                section_name
            )

            graph.add_relationship(
                doc["document_id"],
                section_id,
                "mentions",
                evidence
            )

            if not section_number:
                continue

            statute_id = SECTION_ACT_MAPPING.get(section_number)

            if not statute_id:
                continue

            statute_doc = document_map.get(statute_id)

            if not statute_doc:
                continue

            statutory_evidence = extract_statutory_evidence(
                statute_doc["text"],
                section_number
            )

            if statutory_evidence:

                graph.add_relationship(
                    section_id,
                    statute_id,
                    "belongs_to",
                    statutory_evidence
                )

    return graph


def save_graph(graph):

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    nx.write_graphml(
        graph.graph,
        OUTPUT_PATH
    )


if __name__ == "__main__":

    legal_graph = build_legal_graph()

    print("\nLEGAL KNOWLEDGE GRAPH")
    print("-" * 50)

    print("Total nodes:", legal_graph.graph.number_of_nodes())
    print("Total edges:", legal_graph.graph.number_of_edges())

    relationships = Counter(
        data["relation"]
        for _, _, data in legal_graph.graph.edges(data=True)
    )

    print("\nRelationship counts:")

    for relation, count in relationships.items():
        print(relation, ":", count)

    print("\nLegal paths:")

    path_count = 0

    for source, target, data in legal_graph.graph.edges(data=True):

        if data["relation"] != "belongs_to":
            continue

        for predecessor in legal_graph.graph.predecessors(source):

            if (
                legal_graph.graph.nodes[predecessor]["node_type"]
                == "judgment"
            ):

                print(
                    legal_graph.graph.nodes[predecessor]["title"],
                    "->",
                    legal_graph.graph.nodes[source]["title"],
                    "->",
                    legal_graph.graph.nodes[target]["title"]
                )

                print(
                    "Judgment evidence:",
                    legal_graph.graph.edges[predecessor, source]["evidence"][:200]
                )

                print(
                    "Statutory evidence:",
                    data["evidence"][:250]
                )

                path_count += 1

    print("\nTotal legal paths:", path_count)

    save_graph(legal_graph)

    print("\nGraph saved:", OUTPUT_PATH)
