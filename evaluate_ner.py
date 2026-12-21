
from modules.document_processor import extract_pdf_text
from modules.ner import extract_document_entities


pdf_path = "data/matters/matter-a/petition.pdf"

expected_entities = {
    ("12 February 2026", "DATE"),
    ("15 March 2026", "DATE"),
    ("29 March 2026", "DATE"),
    ("INR 480,000", "MONEY"),
    ("INR 80,000", "MONEY"),
    ("INR 400,000", "MONEY"),
}

pages = extract_pdf_text(pdf_path)
predicted = extract_document_entities(pdf_path, pages)

predicted_entities = {
    (entity["text"], entity["type"])
    for entity in predicted
    if entity["type"] in {"DATE", "MONEY"}
}

true_positives = expected_entities & predicted_entities
false_positives = predicted_entities - expected_entities
false_negatives = expected_entities - predicted_entities

precision = (
    len(true_positives) / len(predicted_entities)
    if predicted_entities else 0
)

recall = len(true_positives) / len(expected_entities)

f1 = (
    2 * precision * recall / (precision + recall)
    if precision + recall else 0
)

print("Expected entities:", len(expected_entities))
print("Predicted entities:", len(predicted_entities))
print("True positives:", len(true_positives))
print("False positives:", len(false_positives))
print("False negatives:", len(false_negatives))

print("\nPrecision:", round(precision, 4))
print("Recall:", round(recall, 4))
print("F1 score:", round(f1, 4))

print("\nFalse positives:", false_positives)
print("False negatives:", false_negatives)
