
import json
import pickle
import hashlib
import numpy as np
from pathlib import Path
from fastembed import TextEmbedding
from modules.text_chunker import chunk_text

CORPUS_PATH = Path("data/clean_corpus/documents.jsonl")
CACHE_PATH = Path("outputs/dense_embeddings.pkl")
MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


class DenseRetriever:

    def __init__(self):
        self.model = TextEmbedding(model_name=MODEL_NAME)
        self.documents = []
        self.chunks = []

        with open(CORPUS_PATH, encoding="utf-8") as file:
            for line in file:
                if line.strip():
                    self.documents.append(json.loads(line))

        for doc in self.documents:
            passages = chunk_text(doc["text"])

            for passage_number, passage in enumerate(passages):
                self.chunks.append({
                    "document_id": doc["document_id"],
                    "passage_number": passage_number,
                    "text": passage,
                    "document": doc
                })

        print("Total documents:", len(self.documents))
        print("Total passages:", len(self.chunks))

        CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)

        corpus_hash = hashlib.sha256(
            CORPUS_PATH.read_bytes()
        ).hexdigest()

        if CACHE_PATH.exists():
            with open(CACHE_PATH, "rb") as file:
                cache = pickle.load(file)

            if (
                cache["corpus_hash"] == corpus_hash
                and cache["model_name"] == MODEL_NAME
                and len(cache["embeddings"]) == len(self.chunks)
            ):
                self.embeddings = cache["embeddings"]
                print("Loaded saved embeddings.")
            else:
                self.embeddings = self.create_embeddings()
                self.save_embeddings(corpus_hash)
        else:
            self.embeddings = self.create_embeddings()
            self.save_embeddings(corpus_hash)

        norms = np.linalg.norm(self.embeddings, axis=1, keepdims=True)
        self.embeddings /= np.maximum(norms, 1e-12)

    def create_embeddings(self):
        print("Creating passage embeddings...")

        embeddings = np.array(
            list(self.model.embed([chunk["text"] for chunk in self.chunks])),
            dtype=np.float32
        )

        return embeddings

    def save_embeddings(self, corpus_hash):
        with open(CACHE_PATH, "wb") as file:
            pickle.dump({
                "corpus_hash": corpus_hash,
                "model_name": MODEL_NAME,
                "embeddings": self.embeddings
            }, file)

        print("Embeddings saved.")

    def search(self, query, top_k=5, filters=None):

        filters = filters or {}

        query_embedding = np.array(
            list(self.model.embed([query]))[0],
            dtype=np.float32
        )

        query_embedding /= max(np.linalg.norm(query_embedding), 1e-12)

        scores = self.embeddings @ query_embedding
        document_scores = {}

        for index, chunk in enumerate(self.chunks):

            doc = chunk["document"]
            doc_id = chunk["document_id"]
            doc_date = doc.get("decision_date")

            if filters.get("court") and doc.get("court") != filters["court"]:
                continue

            if filters.get("document_type") and doc.get("document_type") != filters["document_type"]:
                continue

            if filters.get("decision_date_from"):
                if not doc_date or doc_date < filters["decision_date_from"]:
                    continue

            if filters.get("decision_date_to"):
                if not doc_date or doc_date > filters["decision_date_to"]:
                    continue

            score = float(scores[index])

            if doc_id not in document_scores or score > document_scores[doc_id]["score"]:
                document_scores[doc_id] = {
                    "score": score,
                    "document": doc,
                    "passage_number": chunk["passage_number"],
                    "text": chunk["text"]
                }

        ranked = sorted(
            document_scores.items(),
            key=lambda item: item[1]["score"],
            reverse=True
        )

        results = []

        for doc_id, item in ranked[:top_k]:
            doc = item["document"]

            results.append({
                "rank": len(results) + 1,
                "document_id": doc_id,
                "score": item["score"],
                "passage_number": item["passage_number"],
                "court": doc.get("court"),
                "decision_date": doc.get("decision_date"),
                "document_type": doc.get("document_type"),
                "language": doc.get("language"),
                "bench": doc.get("bench"),
                "text": item["text"]
            })

        return results
