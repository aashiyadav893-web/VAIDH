
from modules.hybrid_retriever import HybridRetriever

retriever = HybridRetriever()

query = input("Enter legal search query: ")

results = retriever.search(query, top_k=5)

for result in results:
    print("\nRank:", results.index(result) + 1)
    print("Bench:", result["bench"])
    print("Score:", round(result["score"], 4))
    print("Text:", result["text"][:300])
