
from modules.knowledge_graph import build_legal_graph

builder = build_legal_graph()
graph = builder.graph

print("\nLEGAL GRAPH PATH TEST")
print("=" * 50)

judgments = [
    node for node, data in graph.nodes(data=True)
    if data["node_type"] == "judgment"
]

statutes = [
    node for node, data in graph.nodes(data=True)
    if data["node_type"] == "statutory_extract"
]

total_paths = 0

for judgment in judgments:

    for statute in statutes:

        try:
            paths = list(
                __import__("networkx").all_simple_paths(
                    graph,
                    source=judgment,
                    target=statute,
                    cutoff=2
                )
            )

            for path in paths:

                total_paths += 1

                print("\nLEGAL PATH:")

                for node in path:
                    print(" ->", graph.nodes[node]["title"])

                print("\nSUPPORTING EVIDENCE:")

                for i in range(len(path) - 1):

                    edge = graph.edges[path[i], path[i + 1]]

                    print("\nRelationship:", edge["relation"])
                    print("Evidence:", edge["evidence"])

        except Exception as error:
            print("Path error:", error)

print("\n" + "=" * 50)
print("Total legal paths found:", total_paths)

if total_paths > 0:
    print("PATH TEST PASSED")
else:
    print("No complete judgment-to-statute paths found.")
