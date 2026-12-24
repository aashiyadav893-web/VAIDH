
import csv
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "outputs" / "task4"

FILES = {
    "contextual_baseline": DATA_DIR / "contextual_baseline" / "dev_predictions.csv",
    "svm": DATA_DIR / "svm_model" / "dev_predictions.csv"
}

OUTPUT_DIR = DATA_DIR / "error_analysis"


def load_predictions(path):
    with path.open("r", encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))


def analyze(name, path):
    if not path.exists():
        print("Missing prediction file:", path)
        return

    rows = load_predictions(path)

    errors = [
        row for row in rows
        if row["actual_label"] != row["predicted_label"]
    ]

    confusion = Counter(
        (row["actual_label"], row["predicted_label"])
        for row in errors
    )

    actual_counts = Counter(row["actual_label"] for row in rows)
    predicted_counts = Counter(row["predicted_label"] for row in rows)

    print("\nMODEL:", name)
    print("Total predictions:", len(rows))
    print("Incorrect predictions:", len(errors))

    print("\nActual label counts:")
    for label, count in sorted(actual_counts.items()):
        print(label, count)

    print("\nPredicted label counts:")
    for label, count in sorted(predicted_counts.items()):
        print(label, count)

    print("\nMost frequent confusions:")
    for (actual, predicted), count in confusion.most_common(15):
        print(f"{actual} -> {predicted}: {count}")

    output_file = OUTPUT_DIR / f"{name}_errors.csv"

    with output_file.open(
        "w", encoding="utf-8-sig", newline=""
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "meeting_id",
                "span_id",
                "text",
                "actual_label",
                "predicted_label"
            ]
        )

        writer.writeheader()
        writer.writerows(errors)

    print("Error file saved:", output_file)


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    for name, path in FILES.items():
        analyze(name, path)


if __name__ == "__main__":
    main()
