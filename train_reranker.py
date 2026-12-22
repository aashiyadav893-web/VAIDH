
import csv
import json
import re
from collections import Counter
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parent
TASK_DIR = ROOT / "data" / "task3"
OUTPUT_DIR = ROOT / "outputs" / "task3"

TRAIN_FILE = TASK_DIR / "pair_review.csv"
DEV_FILE = TASK_DIR / "dev_pair_review.csv"

ITERATIONS = 2000
LEARNING_RATE = 0.05
REGULARIZATION = 0.01


def load_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def tokenize(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def prepare_idf(rows):
    document_frequency = Counter()
    total = len(rows)

    for row in rows:
        document_frequency.update(set(tokenize(row["passage"])))

    return {
        word: np.log(1 + (total - frequency + 0.5) / (frequency + 0.5))
        for word, frequency in document_frequency.items()
    }


def extract_features(question, passage, idf):
    query_tokens = tokenize(question)
    passage_tokens = tokenize(passage)

    query_set = set(query_tokens)
    passage_set = set(passage_tokens)

    if not query_set or not passage_set:
        return np.zeros(5, dtype=float)

    overlap = query_set & passage_set

    coverage = len(overlap) / len(query_set)

    cosine = len(overlap) / np.sqrt(
        len(query_set) * len(passage_set)
    )

    query_bigrams = set(zip(query_tokens, query_tokens[1:]))
    passage_bigrams = set(zip(passage_tokens, passage_tokens[1:]))

    bigram_overlap = (
        len(query_bigrams & passage_bigrams) / len(query_bigrams)
        if query_bigrams else 0.0
    )

    normalized_question = " ".join(query_tokens)
    normalized_passage = " ".join(passage_tokens)

    phrase_match = float(
        normalized_question in normalized_passage
    )

    frequencies = Counter(passage_tokens)
    average_length = max(len(passage_tokens), 1)

    bm25 = 0.0

    for word in query_set:
        frequency = frequencies[word]
        word_idf = idf.get(word, 0.0)

        denominator = frequency + 1.2 * (
            0.25 + 0.75 * average_length / 120
        )

        if denominator:
            bm25 += word_idf * (
                frequency * 2.2 / denominator
            )

    bm25 = bm25 / max(len(query_set), 1)

    return np.array(
        [coverage, cosine, bigram_overlap, phrase_match, bm25],
        dtype=float
    )


def make_training_pairs(rows, idf, use_bigram):
    groups = {}

    for row in rows:
        groups.setdefault(row["question_id"], []).append(row)

    pairs = []

    for question_id, group in groups.items():
        positives = [r for r in group if int(r["label"]) == 1]
        negatives = [r for r in group if int(r["label"]) == 0]

        for positive in positives:
            positive_features = extract_features(
                positive["question"], positive["passage"], idf
            )

            for negative in negatives:
                negative_features = extract_features(
                    negative["question"], negative["passage"], idf
                )

                if not use_bigram:
                    positive_features[2] = 0
                    negative_features[2] = 0

                pairs.append(
                    positive_features - negative_features
                )

    if not pairs:
        raise ValueError("No positive-negative training pairs found.")

    return np.array(pairs, dtype=float)


def train_model(pairs):
    weights = np.zeros(pairs.shape[1], dtype=float)

    for _ in range(ITERATIONS):
        margins = pairs @ weights

        margins = np.clip(margins, -50, 50)
        probabilities = 1 / (1 + np.exp(margins))

        gradient = (
            -(pairs.T @ probabilities) / len(pairs)
            + REGULARIZATION * weights
        )

        weights -= LEARNING_RATE * gradient

    return weights


def evaluate_model(rows, weights, idf, use_bigram):
    groups = {}

    for row in rows:
        groups.setdefault(row["question_id"], []).append(row)

    reciprocal_ranks = []
    predictions = []

    for question_id, group in groups.items():
        scored = []

        for row in group:
            features = extract_features(
                row["question"], row["passage"], idf
            )

            if not use_bigram:
                features[2] = 0

            score = float(features @ weights)

            scored.append((score, row))

        scored.sort(key=lambda item: item[0], reverse=True)

        relevant_rank = None

        for rank, (score, row) in enumerate(scored, start=1):
            predictions.append({
                "question_id": question_id,
                "passage_id": row["passage_id"],
                "label": int(row["label"]),
                "score": score,
                "rank": rank
            })

            if int(row["label"]) == 1 and relevant_rank is None:
                relevant_rank = rank

        reciprocal_ranks.append(
            1 / relevant_rank if relevant_rank and relevant_rank <= 5 else 0
        )

    mrr = float(np.mean(reciprocal_ranks))

    return mrr, predictions


def save_model(name, weights, use_bigram, idf, mrr):
    model = {
        "model_name": name,
        "weights": weights.tolist(),
        "features": [
            "query_coverage",
            "binary_cosine",
            "bigram_overlap",
            "exact_phrase_match",
            "bm25"
        ],
        "use_bigram": use_bigram,
        "idf": idf,
        "validation_mrr_at_5": mrr,
        "iterations": ITERATIONS,
        "learning_rate": LEARNING_RATE,
        "regularization": REGULARIZATION
    }

    path = OUTPUT_DIR / f"{name}.json"

    with path.open("w", encoding="utf-8") as file:
        json.dump(model, file, indent=2)

    return path


def save_predictions(name, predictions):
    path = OUTPUT_DIR / f"{name}_validation_predictions.csv"

    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "question_id",
                "passage_id",
                "label",
                "score",
                "rank"
            ]
        )
        writer.writeheader()
        writer.writerows(predictions)


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    train_rows = load_csv(TRAIN_FILE)
    dev_rows = load_csv(DEV_FILE)

    if any(r["review_status"] != "CHECKED" for r in train_rows + dev_rows):
        raise ValueError("All training and validation pairs must be CHECKED.")

    if len(train_rows) != 60 or len(dev_rows) != 6:
        raise ValueError("Unexpected training or validation row count.")

    train_families = {r["case_family_id"] for r in train_rows}
    dev_families = {r["case_family_id"] for r in dev_rows}

    if train_families & dev_families:
        raise ValueError("Training and validation families overlap.")

    idf = prepare_idf(train_rows)

    configurations = [
        ("reranker_full", True),
        ("reranker_no_bigram", False)
    ]

    results = []

    for name, use_bigram in configurations:
        pairs = make_training_pairs(train_rows, idf, use_bigram)
        weights = train_model(pairs)

        mrr, predictions = evaluate_model(
            dev_rows, weights, idf, use_bigram
        )

        model_path = save_model(
            name, weights, use_bigram, idf, mrr
        )

        save_predictions(name, predictions)

        results.append({
            "model": name,
            "validation_mrr_at_5": mrr,
            "training_pair_comparisons": len(pairs),
            "checkpoint": str(model_path)
        })

        print(f"\n{name}")
        print(f"Training comparisons: {len(pairs)}")
        print(f"Validation MRR@5: {mrr:.4f}")
        print(f"Checkpoint: {model_path}")

    results.sort(
        key=lambda item: item["validation_mrr_at_5"],
        reverse=True
    )

    with (OUTPUT_DIR / "training_results.json").open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(results, file, indent=2)

    print("\nVALIDATION COMPARISON")
    for result in results:
        print(
            result["model"],
            "MRR@5:",
            f'{result["validation_mrr_at_5"]:.4f}'
        )

    print("\nValidation-selected model:", results[0]["model"])
    print("\nTraining completed successfully.")


if __name__ == "__main__":
    main()
