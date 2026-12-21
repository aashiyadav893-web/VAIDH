
from modules.dense_retriever import DenseRetriever

retriever = DenseRetriever()

query = input("Enter legal search query: ")

results = retriever.search(query, top_k=5)

print("\nTop 5 semantically relevant judgments:\n")

for result in results:
    print("Rank:", result["rank"])
    print("Similarity:", round(result["score"], 4))
    print("Language:", result["language"])
    print("Bench:", result["bench"])
    print("Text:", result["text"])
    print("-" * 60)
