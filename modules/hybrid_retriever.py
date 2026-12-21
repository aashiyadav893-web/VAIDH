
from modules.bm25_retriever import BM25Retriever
from modules.dense_retriever import DenseRetriever


class HybridRetriever:

    def __init__(self):
        self.bm25 = BM25Retriever()
        self.dense = DenseRetriever()

    def search(self, query, top_k=5, alpha=0.5, filters=None):

        bm25_results = self.bm25.search(
            query, top_k=244, filters=filters
        )

        dense_results = self.dense.search(
            query, top_k=244, filters=filters
        )

        combined_scores = {}
        documents = {}

        for result in bm25_results:
            doc_id = result["document_id"]
            documents[doc_id] = result

            combined_scores[doc_id] = {
                "bm25_score": 1 / (60 + result["rank"]),
                "dense_score": 0
            }

        for result in dense_results:
            doc_id = result["document_id"]
            documents[doc_id] = result

            if doc_id not in combined_scores:
                combined_scores[doc_id] = {
                    "bm25_score": 0,
                    "dense_score": 0
                }

            combined_scores[doc_id]["dense_score"] = (
                1 / (60 + result["rank"])
            )

        ranked = []

        for doc_id, scores in combined_scores.items():
            final_score = (
                alpha * scores["bm25_score"]
                + (1 - alpha) * scores["dense_score"]
            )

            doc = documents[doc_id]

            ranked.append({
                "document_id": doc_id,
                "score": final_score,
                "court": doc.get("court"),
                "decision_date": doc.get("decision_date"),
                "document_type": doc.get("document_type"),
                "language": doc.get("language"),
                "bench": doc.get("bench"),
                "text": doc["text"]
            })

        ranked.sort(
            key=lambda item: item["score"],
            reverse=True
        )

        results = ranked[:top_k]

        for rank, result in enumerate(results, start=1):
            result["rank"] = rank

        return results
