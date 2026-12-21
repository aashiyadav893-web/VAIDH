
import re
from pathlib import Path


PATTERNS = {
    "DATE": r"\b\d{1,2}[-/ ](?:January|February|March|April|May|June|July|August|September|October|November|December|\d{1,2})[-/ ,]*\d{2,4}\b",
    "MONEY": r"(?:INR|Rs\.?|₹)\s?[\d,]+(?:\.\d{1,2})?",
    "LEGAL_REFERENCE": r"\b(?:Section|Article|Rule|Order)\s+\d+[A-Za-z]?(?:\s+of\s+[\w\s]+Act)?",
    "CASE_REFERENCE": r"\b[A-Z][A-Za-z.\s]+v\.?\s+[A-Z][A-Za-z.\s]+",
    "COURT": r"\b(?:Supreme Court|High Court|District Court|Sessions Court)\b"
}


def extract_entities(text):
    entities = []

    for entity_type, pattern in PATTERNS.items():
        for match in re.finditer(pattern, text, re.IGNORECASE):
            entities.append({
                "text": match.group(),
                "type": entity_type,
                "start": match.start(),
                "end": match.end()
            })

    return entities


def extract_document_entities(pdf_path, extracted_pages):
    all_entities = []

    for page_data in extracted_pages:
        entities = extract_entities(page_data["text"])

        for entity in entities:
            entity["document"] = Path(pdf_path).name
            entity["page"] = page_data["page"]
            entity["method"] = page_data["method"]

        all_entities.extend(entities)

    return all_entities
