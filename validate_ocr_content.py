
import json
from pathlib import Path

data = json.loads(
    Path("outputs/processed_documents.json").read_text(
        encoding="utf-8"
    )
)

checks = {
    "controlled_ocr_en_scan.pdf": [
        "480,000",
        "80,000",
        "NOT",
        "not recorded"
    ],
    "controlled_ocr_hi_scan.pdf": [
        "4,80,000",
        "80,000",
        "नहीं"
    ]
}

for filename, required_terms in checks.items():
    document = next(
        d for d in data["documents"]
        if d["filename"] == filename
    )

    text = " ".join(p["text"] for p in document["pages"])

    print("\nDocument:", filename)

    for term in required_terms:
        found = term.casefold() in text.casefold()
        print(f"{term}: {'PASS' if found else 'FAIL'}")
