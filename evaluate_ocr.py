
import json
import re
from pathlib import Path


OUTPUT_FILE = Path("outputs/processed_documents.json")
REFERENCE_FILE = Path("data/references/ocr_ground_truth.jsonl")
RESULT_FILE = Path("outputs/ocr_evaluation.json")


def repair_encoding(text):
    try:
        return text.encode("cp1252").decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError):
        return text


def normalise(text):
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def character_errors(reference, predicted):
    previous = list(range(len(predicted) + 1))

    for i, ref_char in enumerate(reference, start=1):
        current = [i]

        for j, pred_char in enumerate(predicted, start=1):
            cost = 0 if ref_char == pred_char else 1

            current.append(min(
                current[j - 1] + 1,
                previous[j] + 1,
                previous[j - 1] + cost
            ))

        previous = current

    return previous[-1]


def calculate_cer(reference, predicted):
    errors = character_errors(reference, predicted)

    if not reference:
        return 0.0

    return errors / len(reference)


processed = json.loads(
    OUTPUT_FILE.read_text(encoding="utf-8")
)

references = []

with REFERENCE_FILE.open(encoding="utf-8") as file:
    for line in file:
        references.append(json.loads(line))


results = []

for reference_data in references:

    filename = Path(reference_data["path"]).name

    document = next(
        item for item in processed["documents"]
        if item["filename"] == filename
    )

    page = next(
        item for item in document["pages"]
        if item["page"] == reference_data["page"]
    )

    reference_text = repair_encoding(
        reference_data["reference_text"]
    )

    predicted_text = page["text"]

    reference_normalised = normalise(reference_text)
    predicted_normalised = normalise(predicted_text)

    cer = calculate_cer(
        reference_normalised,
        predicted_normalised
    )

    results.append({
        "document": filename,
        "language": reference_data["language"],
        "method": page["method"],
        "cer": round(cer, 4),
        "accuracy_percent": round((1 - cer) * 100, 2),
        "reference_characters": len(reference_normalised),
        "character_errors": character_errors(
            reference_normalised,
            predicted_normalised
        )
    })


RESULT_FILE.parent.mkdir(parents=True, exist_ok=True)

RESULT_FILE.write_text(
    json.dumps(results, indent=4, ensure_ascii=False),
    encoding="utf-8"
)

print("OCR EVALUATION COMPLETE")

for result in results:
    print("\nDocument:", result["document"])
    print("Language:", result["language"])
    print("CER:", result["cer"])
    print("Character accuracy:", result["accuracy_percent"], "%")
    print("Character errors:", result["character_errors"])

print("\nSaved to:", RESULT_FILE)
