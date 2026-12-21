
import re


def extract_legal_sections(text):

    results = []

    pattern = (
        r"\b(Section\s+\d+[A-Z]?(?:\(\d+\))?"
        r"|Article\s+\d+[A-Z]?)\b"
    )

    for match in re.finditer(pattern, text, re.IGNORECASE):

        start = text.rfind(".", 0, match.start()) + 1
        end = text.find(".", match.end())

        if end == -1:
            end = len(text)

        evidence = text[start:end + 1].strip()

        results.append({
            "reference": match.group(),
            "evidence": evidence
        })

    return results
