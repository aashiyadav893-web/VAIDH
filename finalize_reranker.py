
import csv
import json
from pathlib import Path

import numpy as np

from train_reranker import (
    OUTPUT_DIR,
    ITERATIONS,
    LEARNING_RATE,
    REGULARIZATION,
    load_csv,
    prepare_idf,
    make_training_pairs,
    train_model
)


def main():
    train_rows = load_csv(
        Path("data/task3/pair_review.csv")
    )

    dev_rows = load_csv(
        Path("data/task3/dev_pair_review.csv")
    )

    all_rows = train_rows + dev_rows

    if any(row["review_status"] != "CHECKED" for row in all_rows):
        raise ValueError("Unreviewed pairs detected.")

    idf = prepare_idf(all_rows)

    configurations = [
        ("final_reranker_full", True),
        ("final_reranker_no_bigram", False)
    ]

    for name, use_bigram in configurations:
        pairs = make_training_pairs(
            all_rows, idf, use_bigram
        )

        weights = train_model(pairs)

        checkpoint = {
            "model_name": name,
            "weights": weights.tolist(),
            "use_bigram": use_bigram,
            "idf": idf,
            "iterations": ITERATIONS,
            "learning_rate": LEARNING_RATE,
            "regularization": REGULARIZATION,
            "training_rows": len(all_rows),
            "training_questions": len(
                set(row["question_id"] for row in all_rows)
            ),
            "training_case_families": len(
                set(row["case_family_id"] for row in all_rows)
            )
        }

        path = OUTPUT_DIR / f"{name}.json"

        with path.open("w", encoding="utf-8") as file:
            json.dump(checkpoint, file, indent=2)

        print(name)
        print("Training rows:", len(all_rows))
        print("Training comparisons:", len(pairs))
        print("Saved:", path)


if __name__ == "__main__":
    main()
