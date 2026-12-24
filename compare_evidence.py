
import re
import json
import fitz
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MATTER_DIR = ROOT / "data" / "matters" / "matter-a"
OUTPUT_DIR = ROOT / "outputs" / "task4"

DOCUMENTS = {
    "petition": "petition.pdf",
    "original_reply": "response_v1.pdf",
    "corrected_reply": "response_v2.pdf"
}

PAYMENT_TERMS = re.compile(
    r"\b(pay(?:ment)?|paid|received|receipt|settled|"
    r"unpaid|partially|fully|dues|amount)\b",
    re.IGNORECASE
)

MONEY_PATTERN = re.compile(
    r"(?:INR|Rs\.?|₹)\s*[\d,]+(?:\.\d{1,2})?",
    re.IGNORECASE
)

DATE_PATTERN = re.compile(
    r"\b\d{1,2}\s+"
    r"(?:January|February|March|April|May|June|July|August|"
    r"September|October|November|December)\s+\d{4}\b",
    re.IGNORECASE
)


def extract_document(path):
    pages = []

    with fitz.open(path) as pdf:
        for page_number, page in enumerate(pdf, start=1):
            text = page.get_text("text")

            pages.append({
                "page": page_number,
                "text": text
            })

    return pages


def split_sentences(text):
    return re.split(r"(?<=[.!?])\s+(?=[A-Z])", text.strip())


def extract_payment_evidence(document_name, filename):
    path = MATTER_DIR / filename

    if not path.exists():
        raise FileNotFoundError(path)

    pages = extract_document(path)
    matches = []

    for page in pages:
        sentences = split_sentences(page["text"])

        for sentence in sentences:
            sentence = " ".join(sentence.split())

            if not sentence or not PAYMENT_TERMS.search(sentence):
                continue

            amounts = MONEY_PATTERN.findall(sentence)
            dates = DATE_PATTERN.findall(sentence)

            matches.append({
                "document": document_name,
                "source_file": str(path.relative_to(ROOT)),
                "page": page["page"],
                "sentence": sentence,
                "amounts": amounts,
                "dates": dates
            })

    return matches


def classify_payment_status(sentences):
    text = " ".join(
        item["sentence"] for item in sentences
    ).lower()

    if "partially paid" in text or "partial payment" in text:
        return "partially paid"

    if "fully paid" in text or "fully settled" in text:
        return "fully paid"

    if "unpaid" in text or "not paid" in text:
        return "unpaid"

    return "not established"


def build_comparison():
    evidence = {}

    for document_name, filename in DOCUMENTS.items():
        evidence[document_name] = extract_payment_evidence(
            document_name,
            filename
        )

    comparison = {}

    for document_name, sentences in evidence.items():
        amounts = []
        dates = []

        for item in sentences:
            amounts.extend(item["amounts"])
            dates.extend(item["dates"])

        comparison[document_name] = {
            "payment_status": classify_payment_status(sentences),
            "amounts_mentioned": list(dict.fromkeys(amounts)),
            "payment_dates_mentioned": list(dict.fromkeys(dates)),
            "evidence": sentences
        }

    return comparison


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    comparison = build_comparison()

    output_path = OUTPUT_DIR / "payment_evidence_comparison.json"

    output_path.write_text(
        json.dumps(comparison, indent=4, ensure_ascii=False),
        encoding="utf-8"
    )

    print("PAYMENT EVIDENCE COMPARISON")
    print("=" * 60)

    for document, details in comparison.items():
        print(f"\nDocument: {document}")
        print("Payment status:", details["payment_status"])
        print("Amounts:", details["amounts_mentioned"])
        print("Dates:", details["payment_dates_mentioned"])

        for item in details["evidence"]:
            print(
                f"Page {item['page']}: "
                f"{item['sentence']}"
            )

    print("\nSaved:", output_path)


if __name__ == "__main__":
    main()
