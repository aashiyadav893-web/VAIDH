
from modules.knowledge_graph import build_legal_graph

graph_builder = build_legal_graph()
graph = graph_builder.graph

print("\nKNOWLEDGE GRAPH TEST")
print("-" * 40)

print("Total nodes:", graph.number_of_nodes())
print("Total edges:", graph.number_of_edges())

document_nodes = [
    node for node, data in graph.nodes(data=True)
    if data["node_type"] in ["judgment", "statutory_extract"]
]

section_nodes = [
    node for node, data in graph.nodes(data=True)
    if data["node_type"] == "legal_section"
]

evidence_edges = [
    (source, target, data)
    for source, target, data in graph.edges(data=True)
    if data.get("evidence")
]

print("Document nodes:", len(document_nodes))
print("Legal section nodes:", len(section_nodes))
print("Edges with evidence:", len(evidence_edges))

print("\nRelationship types:")

for source, target, data in graph.edges(data=True):
    print(
        graph.nodes[source]["title"],
        "->",
        graph.nodes[target]["title"],
        "|",
        data["relation"]
    )

assert len(document_nodes) == 9
assert len(section_nodes) > 0
assert len(evidence_edges) == graph.number_of_edges()

print("\nAll knowledge graph tests passed.")
