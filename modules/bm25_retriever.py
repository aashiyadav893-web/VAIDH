
import json
import re
from pathlib import Path
from rank_bm25 import BM25Okapi

CORPUS_PATH = Path("data/clean_corpus/documents.jsonl")


def tokenize(text):
    return re.findall(r"\b[a-zA-Z0-9]+\b", text.lower())


class BM25Retriever:

    def __init__(self):
        self.documents = []

        with open(CORPUS_PATH, encoding="utf-8") as file:
            for line in file:
                if line.strip():
                    self.documents.append(json.loads(line))

        self.tokenized_documents = [
            tokenize(doc["text"])
            for doc in self.documents
        ]

        self.bm25 = BM25Okapi(self.tokenized_documents)

    
    def search(self, query, top_k=5, filters=None):
        query_tokens = tokenize(query)

        if not query_tokens:
            return []

        filters = filters or {}
        scores = self.bm25.get_scores(query_tokens)

        ranked_indices = sorted(
            range(len(scores)),
            key=lambda i: scores[i],
            reverse=True
        )

        results = []

        for index in ranked_indices:
            doc = self.documents[index]

            if filters.get("court"):
                if doc.get("court") != filters["court"]:
                    continue

            if filters.get("document_type"):
                if doc.get("document_type") != filters["document_type"]:
                    continue

            doc_date = doc.get("decision_date")

            if filters.get("decision_date_from"):
                if not doc_date or doc_date < filters["decision_date_from"]:
                    continue

            if filters.get("decision_date_to"):
                if not doc_date or doc_date > filters["decision_date_to"]:
                    continue

            results.append({
                "rank": len(results) + 1,
                "document_id": doc["document_id"],
                "score": float(scores[index]),
                "court": doc.get("court"),
                "decision_date": doc_date,
                "document_type": doc.get("document_type"),
                "language": doc.get("language"),
                "bench": doc.get("bench"),
                "text": doc["text"][:500]
            })

            if len(results) >= top_k:
                break

        return results
