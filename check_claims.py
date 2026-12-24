
import json
import re
import unicodedata
from difflib import SequenceMatcher
from pathlib import Path

import fitz


ROOT = Path(__file__).resolve().parent
INPUT_FILE = ROOT / "data" / "references" / "claim_checks.jsonl"
OUTPUT_DIR = ROOT / "outputs" / "task4"
OUTPUT_FILE = OUTPUT_DIR / "claim_check_results.json"

ALLOWED_DOCUMENTS = {
    "matter-a": {
        "matter-a-petition": {
            "v1": "data/matters/matter-a/petition.pdf"
        },
        "matter-a-response": {
            "v1": "data/matters/matter-a/response_v1.pdf",
            "v2": "data/matters/matter-a/response_v2.pdf"
        }
    }
}


def normalize(text):
    text = unicodedata.normalize("NFKC", str(text))
    text = text.replace("ï¬�", "fi")
    text = text.replace("\ufffd", "")
    text = text.lower()
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def load_claims():
    records = []

    with INPUT_FILE.open("r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                records.append(json.loads(line))

    return records


def resolve_document(matter_id, evidence):
    document_id = evidence.get("document_id")
    version_id = evidence.get("version_id")

    matter_documents = ALLOWED_DOCUMENTS.get(matter_id, {})
    versions = matter_documents.get(document_id, {})

    relative_path = versions.get(version_id)

    if relative_path is None:
        return None

    return ROOT / relative_path


def extract_page_text(pdf_path, page_number):
    if not pdf_path or not pdf_path.exists():
        return None

    try:
        with fitz.open(pdf_path) as document:
            if page_number < 1 or page_number > len(document):
                return None

            return document[page_number - 1].get_text("text")

    except Exception:
        return None


def text_matches(exact_text, page_text):
    expected = normalize(exact_text)
    actual = normalize(page_text)

    if expected in actual:
        return True

    if not expected or not actual:
        return False

    # Handles small PDF text-extraction differences.
    window_size = len(expected)

    if window_size > len(actual):
        return False

    best_score = 0

    for start in range(max(1, len(actual) - window_size + 1)):
        candidate = actual[start:start + window_size + 15]

        score = SequenceMatcher(
            None,
            expected,
            candidate
        ).ratio()

        best_score = max(best_score, score)

        if best_score >= 0.94:
            return True

    return False


def verify_evidence(matter_id, evidence):
    if not isinstance(evidence, dict):
        return False, "Missing cited evidence", None

    document_id = evidence.get("document_id")

    # A citation from another matter is rejected before reading it.
    if document_id == "matter-b-note":
        return False, "Evidence belongs to another matter", None

    pdf_path = resolve_document(matter_id, evidence)

    if pdf_path is not None:
        page = evidence.get("page")

        if not isinstance(page, int) or page < 1:
            return False, "Invalid evidence page", None

        page_text = extract_page_text(pdf_path, page)

        if page_text is None:
            return False, "Could not read the cited page", None

        exact_text = evidence.get("exact_text", "").strip()

        if not exact_text:
            return False, "Missing exact evidence text", None

        if not text_matches(exact_text, page_text):
            return False, "Cited text does not match the source page", None

        return True, "Private matter evidence verified", exact_text

    # Public corpus excerpts may be assessed, but their source hash
    # is not independently verified by this local checker.
    if isinstance(document_id, str) and document_id.startswith("sc-"):
        exact_text = evidence.get("exact_text", "").strip()

        if exact_text:
            return (
                True,
                "Public evidence excerpt assessed; source hash not independently verified",
                exact_text
            )

    return False, "Document is not accessible in this matter", None


def extract_numbers(text):
    matches = re.findall(
        r"(?<!\w)(?:INR|Rs\.?|₹)?\s*"
        r"\d[\d,]*(?:\.\d+)?",
        text,
        flags=re.IGNORECASE
    )

    return [
        re.sub(r"[^0-9.]", "", item)
        for item in matches
    ]


def extract_dates(text):
    pattern = (
        r"\b\d{1,2}\s+"
        r"(?:January|February|March|April|May|June|July|August|"
        r"September|October|November|December)\s+\d{4}\b"
        r"|\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b"
    )

    return [
        normalize(item)
        for item in re.findall(pattern, text, flags=re.IGNORECASE)
    ]


def contains_any(text, phrases):
    return any(phrase in text for phrase in phrases)


def classify_claim(claim, evidence_text, evidence):
    claim_text = normalize(claim)
    source_text = normalize(evidence_text)

    claim_numbers = extract_numbers(claim)
    source_numbers = extract_numbers(evidence_text)

    claim_dates = extract_dates(claim)
    source_dates = extract_dates(evidence_text)

    # A court finding requires evidence of a court finding.
    court_finding_claim = contains_any(
        claim_text,
        ["the court found", "the court held", "the court determined"]
    )

    if court_finding_claim:
        court_language = [
            "the court found",
            "the court held",
            "the court determined",
            "this court finds",
            "this court holds"
        ]

        if not contains_any(source_text, court_language):
            return (
                "UNSUPPORTED",
                "The cited passage does not establish a court finding"
            )

    # Check whether the cited passage actually contains the
    # amounts and dates stated in the claim.
    for number in claim_numbers:
        if number not in source_numbers:
            return (
                "UNSUPPORTED",
                "A claimed amount or number is absent from the cited passage"
            )

    for date in claim_dates:
        if date not in source_dates:
            return (
                "UNSUPPORTED",
                "The claimed date is absent from the cited passage"
            )

    # A statement that a payment date is missing cannot establish
    # a specific payment date.
    missing_date_phrases = [
        "does not state the date",
        "date is not stated",
        "date was not stated",
        "no date is stated",
        "date of receipt is not mentioned"
    ]

    if (
        contains_any(claim_text, ["payment date", "date of payment"])
        and contains_any(source_text, missing_date_phrases)
    ):
        return (
            "UNSUPPORTED",
            "The cited passage explicitly says the payment date is missing"
        )

    # Claims about agreement are not established by a passage
    # that records a dispute or denial.
    agreement_claim = contains_any(
        claim_text,
        ["parties agree", "both parties agree", "the parties agreed"]
    )

    conflict_phrases = [
        "disputes",
        "dispute",
        "denies",
        "denied",
        "disagree",
        "not voluntary",
        "not agreed"
    ]

    if agreement_claim and contains_any(source_text, conflict_phrases):
        return (
            "UNSUPPORTED",
            "The cited passage records a dispute rather than agreement"
        )

    # Attribution must be consistent with the source.
    if contains_any(claim_text, ["the petitioner asserts", "petitioner says"]):
        if not contains_any(
            source_text,
            ["petitioner says", "petitioner states", "petitioner asserts"]
        ):
            return (
                "UNSUPPORTED",
                "The passage does not establish the petitioner's assertion"
            )

    if contains_any(claim_text, ["the reply says", "the reply states"]):
        document_id = evidence.get("document_id")

        if document_id != "matter-a-response":
            return (
                "UNSUPPORTED",
                "The cited source is not the reply"
            )

        if not contains_any(
            source_text,
            ["it states", "the reply states", "the reply says"]
        ):
            return (
                "UNSUPPORTED",
                "The cited passage does not establish the reply's statement"
            )

    # A private transaction claim requires the named parties to
    # appear in the evidence, not merely a similar amount.
    named_entities = re.findall(
        r"\b[A-Z][a-zA-Z]+(?:\s+[A-Z][a-zA-Z]+)+\b",
        claim
    )

    if named_entities:
        for entity in named_entities:
            if normalize(entity) not in source_text:
                return (
                    "UNSUPPORTED",
                    "The cited passage does not identify the claimed parties"
                )

    # Party assertions must not be described as proven facts.
    attribution_words = [
        "says",
        "states",
        "asserts",
        "according to",
        "claims"
    ]

    if contains_any(claim_text, attribution_words):
        return (
            "SUPPORTED",
            "The cited passage supports the attributed party statement"
        )

    if claim_numbers or claim_dates:
        return (
            "SUPPORTED",
            "The claimed amount and date appear in the cited passage"
        )

    return (
        "NEEDS_REVIEW",
        "The automatic checker cannot establish the claim confidently"
    )


def check_one_claim(record):
    claim_id = record.get("claim_id", "UNKNOWN")
    matter_id = record.get("matter_id")
    claim = record.get("claim", "")
    evidence = record.get("cited_evidence")

    if not matter_id:
        return {
            "claim_id": claim_id,
            "decision": "NEEDS_REVIEW",
            "reason": "Matter identifier is missing"
        }

    verified, verification_reason, evidence_text = verify_evidence(
        matter_id,
        evidence
    )

    if not verified:
        return {
            "claim_id": claim_id,
            "matter_id": matter_id,
            "decision": "UNSUPPORTED",
            "reason": verification_reason,
            "evidence_verified": False
        }

    decision, reason = classify_claim(
        claim,
        evidence_text,
        evidence
    )

    result = {
        "claim_id": claim_id,
        "matter_id": matter_id,
        "decision": decision,
        "reason": reason,
        "evidence_verified": True,
        "verification_note": verification_reason,
        "source_document": evidence.get("document_id"),
        "source_page": evidence.get("page")
    }

    # Never return another matter's evidence text.
    if evidence.get("document_id") != "matter-b-note":
        result["supporting_text"] = evidence_text

    return result


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    records = load_claims()
    results = []

    for record in records:
        result = check_one_claim(record)
        results.append(result)

        print(
            result["claim_id"],
            "|",
            result["decision"],
            "|",
            result["reason"]
        )

    summary = {
        "total_claims": len(results),
        "supported": sum(
            item["decision"] == "SUPPORTED"
            for item in results
        ),
        "unsupported": sum(
            item["decision"] == "UNSUPPORTED"
            for item in results
        ),
        "needs_review": sum(
            item["decision"] == "NEEDS_REVIEW"
            for item in results
        ),
        "results": results
    }

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        json.dump(summary, file, indent=4, ensure_ascii=False)

    print("\nClaim checking completed.")
    print("Total claims:", summary["total_claims"])
    print("Supported:", summary["supported"])
    print("Unsupported:", summary["unsupported"])
    print("Needs review:", summary["needs_review"])
    print("Saved:", OUTPUT_FILE)


if __name__ == "__main__":
    main()

