
from modules.bm25_retriever import BM25Retriever

retriever = BM25Retriever()

query = input("Enter legal search query: ")

results = retriever.search(query, top_k=5)

print("\nTop 5 relevant judgments:\n")

for result in results:
    print("Rank:", result["rank"])
    print("Score:", round(result["score"], 4))
    print("Language:", result["language"])
    print("Bench:", result["bench"])
    print("Text:", result["text"])
    print("-" * 60)
