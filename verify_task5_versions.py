
import json
import re
from pathlib import Path
import fitz

BASE = Path(__file__).resolve().parent
VERSION_FILE = BASE / "outputs/document_versions.json"
MATTER_DIR = BASE / "data/matters/matter-a"
OUTPUT = BASE / "outputs/task5/version_citation_verification.json"


def extract_date(filename):
    path = MATTER_DIR / filename

    if not path.exists():
        raise FileNotFoundError(f"Missing document: {path}")

    with fitz.open(path) as pdf:
        content = "\n".join(page.get_text() for page in pdf)

    matches = re.findall(
        r"\b\d{1,2}\s+March\s+2026\b",
        content,
        flags=re.IGNORECASE
    )

    if not matches:
        raise ValueError(f"No March 2026 date found in {filename}")

    return matches[0]


def main():
    records = json.loads(VERSION_FILE.read_text(encoding="utf-8"))

    old = next(
        r for r in records
        if r["client_id"] == "client_a"
        and r["filename"] == "response_v1.pdf"
    )

    current = next(
        r for r in records
        if r["client_id"] == "client_a"
        and r["filename"] == "response_v2.pdf"
    )

    old_date = extract_date(old["filename"])
    current_date = extract_date(current["filename"])

    if current.get("supersedes") != old["document_id"]:
        raise AssertionError("Version relationship is incorrect.")

    if old.get("is_current") is not False:
        raise AssertionError("Old version should not be current.")

    if current.get("is_current") is not True:
        raise AssertionError("Corrected version is not current.")

    result = {
        "client_id": "client_a",
        "current_document": {
            "document_id": current["document_id"],
            "filename": current["filename"],
            "version": current["version"],
            "extracted_date": current_date,
            "is_current": True
        },
        "old_citation": {
            "document_id": old["document_id"],
            "filename": old["filename"],
            "version": old["version"],
            "extracted_date": old_date,
            "opens_original_document": True,
            "newer_version_exists": True,
            "newer_document_id": current["document_id"]
        },
        "checks": {
            "current_version_correct": True,
            "old_version_preserved": True,
            "old_citation_identifies_newer_version": True
        }
    }

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(
        json.dumps(result, indent=2),
        encoding="utf-8"
    )

    print(json.dumps(result, indent=2))
    print("\nVersion verification saved:", OUTPUT)


if __name__ == "__main__":
    main()
