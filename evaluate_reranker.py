
import json
from pathlib import Path

from modules.hybrid_retriever import HybridRetriever
from prepare_reranker_data import load_documents, create_passages
from train_reranker import extract_features


ROOT = Path(__file__).resolve().parent

QUERY_FILE = ROOT / "data/evaluation/retrieval_queries.jsonl"
REFERENCE_FILE = ROOT / "data/evaluation/retrieval_reference_passages.jsonl"

FULL_CHECKPOINT = ROOT / "outputs/task3/final_reranker_full.json"
NO_BIGRAM_CHECKPOINT = ROOT / "outputs/task3/final_reranker_no_bigram.json"

OUTPUT_DIR = ROOT / "outputs/task3"

TOP_DOCUMENTS = 20
TOP_PASSAGES = 20
TOP_K = 5

RRF_K = 60
OVERLAP_THRESHOLD = 0.50


def load_jsonl(path):
    rows = []

    with open(path, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                rows.append(json.loads(line))

    return rows


def load_checkpoint(path):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def save_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)


def overlap_ratio(candidate, reference):
    candidate_start = candidate["start_offset"]
    candidate_end = candidate["end_offset"]

    reference_start = reference["offset_start"]
    reference_end = reference["offset_end"]

    intersection = max(
        0,
        min(candidate_end, reference_end)
        - max(candidate_start, reference_start)
    )

    reference_length = reference_end - reference_start

    if reference_length <= 0:
        return 0.0

    return intersection / reference_length


def matches_reference(candidate, reference):
    if candidate["document_id"] != reference["document_id"]:
        return False

    return (
        overlap_ratio(candidate, reference)
        >= OVERLAP_THRESHOLD
    )


def evaluate_ranking(ranked, references):
    matched_references = set()
    first_relevant_rank = None

    for rank, candidate in enumerate(ranked[:TOP_K], start=1):
        for reference_index, reference in enumerate(references):

            if reference_index in matched_references:
                continue

            if matches_reference(candidate, reference):
                matched_references.add(reference_index)

                if first_relevant_rank is None:
                    first_relevant_rank = rank

    total_references = len(references)

    if total_references == 0:
        recall = 0.0
    else:
        recall = len(matched_references) / total_references

    if first_relevant_rank is None:
        mrr = 0.0
    else:
        mrr = 1.0 / first_relevant_rank

    return recall, mrr



def build_candidate_pool(
    query,
    hybrid_results,
    document_map,
    idf
):
    all_candidates = []

    for document_rank, result in enumerate(
        hybrid_results,
        start=1
    ):
        document_id = result["document_id"]
        document = document_map.get(document_id)

        if document is None:
            continue

        passages = create_passages(document, "public_eval")

        for passage in passages:
            features = extract_features(
                query,
                passage["passage"],
                idf
            )

            item = dict(passage)

            item["hybrid_document_rank"] = document_rank
            item["hybrid_document_score"] = result["score"]
            item["passage_lexical_score"] = float(features[4])

            all_candidates.append(item)

    if not all_candidates:
        return []

    all_candidates.sort(
        key=lambda item: item["passage_lexical_score"],
        reverse=True
    )

    for rank, item in enumerate(all_candidates, start=1):
        item["passage_lexical_rank"] = rank

    for item in all_candidates:
        document_rrf = 1 / (
            RRF_K + item["hybrid_document_rank"]
        )

        passage_rrf = 1 / (
            RRF_K + item["passage_lexical_rank"]
        )

        item["candidate_selection_score"] = (
            0.5 * document_rrf
            + 0.5 * passage_rrf
        )

    all_candidates.sort(
        key=lambda item: item["candidate_selection_score"],
        reverse=True
    )

    candidates = all_candidates[:TOP_PASSAGES]

    for rank, item in enumerate(candidates, start=1):
        item["candidate_rank"] = rank

    return candidates


def rerank_candidates(query, candidates, checkpoint):
    weights = checkpoint["weights"]
    idf = checkpoint["idf"]
    use_bigram = checkpoint["use_bigram"]

    ranked = []

    for candidate in candidates:
        features = extract_features(
            query,
            candidate["passage"],
            idf
        )

        if not use_bigram:
            features[2] = 0

        score = sum(
            float(feature) * float(weight)
            for feature, weight in zip(features, weights)
        )

        item = dict(candidate)
        item["reranker_score"] = score

        ranked.append(item)

    ranked.sort(
        key=lambda item: item["reranker_score"],
        reverse=True
    )

    for rank, item in enumerate(ranked, start=1):
        item["reranker_rank"] = rank

    return ranked


def get_top_results(ranked):
    results = []

    for item in ranked[:TOP_K]:
        results.append({
            "passage_id": item["passage_id"],
            "document_id": item["document_id"],
            "start_offset": item["start_offset"],
            "end_offset": item["end_offset"],
            "score": item.get(
                "reranker_score",
                item.get("candidate_selection_score", 0.0)
            ),
            "passage": item["passage"]
        })

    return results


def main():
    print("Loading documents...")

    documents = load_documents()

    document_map = {
        document["document_id"]: document
        for document in documents
    }

    queries = load_jsonl(QUERY_FILE)
    references = load_jsonl(REFERENCE_FILE)

    reference_map = {
        item["query_id"]: item["relevant_passages"]
        for item in references
    }

    full_checkpoint = load_checkpoint(FULL_CHECKPOINT)
    no_bigram_checkpoint = load_checkpoint(NO_BIGRAM_CHECKPOINT)

    hybrid = HybridRetriever()

    methods = {
        "Hybrid baseline": None,
        "Hybrid + full reranker": full_checkpoint,
        "Hybrid + no-bigram reranker": no_bigram_checkpoint
    }

    details = []
    summary = {}

    print("Total documents:", len(documents))
    print("Total queries:", len(queries))
    print("Loaded reranker checkpoints.")
    print()

    for method_name, checkpoint in methods.items():

        print("Evaluating:", method_name)

        total_recall = 0.0
        total_mrr = 0.0
        evaluated_queries = 0

        for query_item in queries:

            query_id = query_item["query_id"]
            question = query_item["question"]

            filters = {}

            for field in [
                "court",
                "decision_date_from",
                "decision_date_to",
                "document_type"
            ]:
                if query_item.get(field) is not None:
                    filters[field] = query_item[field]

            hybrid_results = hybrid.search(
                question,
                top_k=TOP_DOCUMENTS,
                alpha=0.5,
                filters=filters
            )

            references_for_query = reference_map.get(
                query_id,
                []
            )

            if not references_for_query:
                print(query_id, "SKIPPED: no references")
                continue

            candidates = build_candidate_pool(
                question,
                hybrid_results,
                document_map,
                full_checkpoint["idf"]
            )

            if checkpoint is None:
                ranked = sorted(
                    candidates,
                    key=lambda item: item[
                        "candidate_selection_score"
                    ],
                    reverse=True
                )
            else:
                ranked = rerank_candidates(
                    question,
                    candidates,
                    checkpoint
                )

            recall, mrr = evaluate_ranking(
                ranked,
                references_for_query
            )

            total_recall += recall
            total_mrr += mrr
            evaluated_queries += 1

            details.append({
                "method": method_name,
                "query_id": query_id,
                "question": question,
                "candidate_count": len(candidates),
                "recall_at_5": recall,
                "mrr_at_5": mrr,
                "top_5": get_top_results(ranked)
            })

            print(
                query_id,
                "| Candidates:",
                len(candidates),
                "| Recall@5:",
                round(recall, 4),
                "| MRR@5:",
                round(mrr, 4)
            )

        if evaluated_queries:
            average_recall = total_recall / evaluated_queries
            average_mrr = total_mrr / evaluated_queries
        else:
            average_recall = 0.0
            average_mrr = 0.0

        summary[method_name] = {
            "Recall@5": average_recall,
            "MRR@5": average_mrr,
            "evaluated_queries": evaluated_queries
        }

        print(
            "Average Recall@5:",
            round(average_recall, 4)
        )

        print(
            "Average MRR@5:",
            round(average_mrr, 4)
        )

        print()

    save_json(
        OUTPUT_DIR / "public_reranker_details.json",
        details
    )

    save_json(
        OUTPUT_DIR / "public_reranker_summary.json",
        summary
    )

    print("FINAL PUBLIC EVALUATION")
    print("-" * 65)

    for method_name, metrics in summary.items():
        print(method_name)
        print(
            "Recall@5:",
            round(metrics["Recall@5"], 4)
        )
        print(
            "MRR@5:",
            round(metrics["MRR@5"], 4)
        )
        print()

    print("Saved:")
    print(OUTPUT_DIR / "public_reranker_details.json")
    print(OUTPUT_DIR / "public_reranker_summary.json")


if __name__ == "__main__":
    main()

