
import csv
import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

INPUT_FILE = (
    BASE_DIR / "outputs" / "task4"
    / "client_a_minutes" / "verified_evidence.csv"
)

OUTPUT_DIR = (
    BASE_DIR / "outputs" / "task4"
    / "client_a_minutes"
)

JSON_OUTPUT = OUTPUT_DIR / "client_a_final_minutes.json"
MD_OUTPUT = OUTPUT_DIR / "client_a_final_minutes.md"


SECTION_NAMES = [
    "decisions",
    "action_items",
    "deadlines",
    "document_status",
    "risks",
    "open_questions",
    "recommendations",
    "other_relevant_statements",
]


def reviewed_role(text, predicted_role):
    text_lower = text.lower().strip()

    if "suggestion for discussion, not a commitment" in text_lower:
        return "RECOMMENDATION"

    if "i suggest keeping both files available" in text_lower:
        return "RECOMMENDATION"

    if "corrected reply puts it on 30 march 2026" in text_lower:
        return "DOCUMENT_STATUS"

    if "different copies of one response" in text_lower:
        return "DOCUMENT_STATUS"

    if "i will not replace a missing bank record" in text_lower:
        return "DECISION"

    if "petition's missing payment date must remain missing" in text_lower:
        return "DECISION"

    if text_lower == "i accept that action.":
        return "OTHER"

    if "we have not checked the supporting bank documents" in text_lower:
        return "OPEN_QUESTION"

    if "i am recording this as an action" in text_lower:
        return "OPEN_QUESTION"

    return predicted_role


def classify_action_status(text):
    text_lower = text.lower()

    if "the note will describe the stored sources" in text_lower:
        return "COMMITTED"

    cancelled_patterns = [
        "cancelled",
        "canceled",
        "withdrawn",
        "no longer",
    ]

    revised_patterns = [
        "instead",
        "revised",
        "rather than",
        "changed",
    ]

    tentative_patterns = [
        "might",
        "maybe",
        "could",
        "perhaps",
        "suggest",
        "consider",
        "propose",
    ]

    committed_patterns = [
        "i will",
        "we will",
        "must",
        "will send",
        "please send",
        "agreed to",
        "responsible for",
    ]

    if any(x in text_lower for x in cancelled_patterns):
        return "CANCELLED"

    if any(x in text_lower for x in revised_patterns):
        return "REVISED"

    if any(x in text_lower for x in tentative_patterns):
        return "TENTATIVE"

    if any(x in text_lower for x in committed_patterns):
        return "COMMITTED"

    return "REQUIRES_CONFIRMATION"


def build_record(row):
    text = row.get("transcript_text", "").strip()

    if not text:
        raise ValueError(
            f"Empty transcript text for span {row.get('span_id')}"
        )

    predicted_role = row.get("predicted_label", "OTHER").strip()
    final_role = reviewed_role(text, predicted_role)

    record = {
        "meeting_id": row.get("meeting_id", ""),
        "turn_id": row.get("turn_id", ""),
        "speaker": row.get("speaker", ""),
        "span_id": row.get("span_id", ""),
        "start": int(row["start"]),
        "end": int(row["end"]),
        "statement": text,
        "predicted_role": predicted_role,
        "final_role": final_role,
        "reviewed_role_override": final_role != predicted_role,
    }

    if final_role == "ACTION_ITEM":
        record["status"] = classify_action_status(text)

    return record


def assign_section(record):
    mapping = {
        "DECISION": "decisions",
        "ACTION_ITEM": "action_items",
        "DEADLINE": "deadlines",
        "DOCUMENT_STATUS": "document_status",
        "RISK": "risks",
        "OPEN_QUESTION": "open_questions",
        "RECOMMENDATION": "recommendations",
    }

    return mapping.get(
        record["final_role"],
        "other_relevant_statements",
    )


def make_markdown(data):
    titles = {
        "decisions": "Decisions",
        "action_items": "Action Items",
        "deadlines": "Deadlines",
        "document_status": "Document Status",
        "risks": "Risks",
        "open_questions": "Open Questions",
        "recommendations": "Recommendations",
        "other_relevant_statements": "Other Relevant Statements",
    }

    lines = [
        "# Client A Meeting Minutes",
        "",
        f"Meeting ID: {data['meeting_id']}",
        "",
        "## Evidence Verification",
        "",
        f"- Total spans: {data['evidence_verification']['total_spans']}",
        f"- Verified: {data['evidence_verification']['verified']}",
        f"- Mismatched: {data['evidence_verification']['mismatched']}",
        f"- Missing predictions: {data['evidence_verification']['missing_predictions']}",
        "",
    ]

    for section in SECTION_NAMES:
        records = data["sections"][section]

        lines.extend([
            f"## {titles[section]}",
            "",
        ])

        if not records:
            lines.extend([
                "No statements classified in this section.",
                "",
            ])
            continue

        for item in records:
            lines.append(
                f"- **{item['turn_id']} — {item['speaker']}:** "
                f"{item['statement']}"
            )

            if item.get("status"):
                lines.append(
                    f"  - Status: {item['status']}"
                )

            if item["reviewed_role_override"]:
                lines.append(
                    f"  - Reviewed role: {item['final_role']} "
                    f"(model prediction: {item['predicted_role']})"
                )

            lines.append(
                f"  - Source span: `{item['span_id']}` "
                f"(offsets {item['start']}–{item['end']})"
            )

        lines.append("")

    return "\n".join(lines)


def main():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(INPUT_FILE)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with INPUT_FILE.open(
        "r",
        encoding="utf-8-sig",
        newline="",
    ) as file:
        rows = list(csv.DictReader(file))

    if not rows:
        raise ValueError("No records found in verified_evidence.csv")

    required_columns = {
        "meeting_id",
        "span_id",
        "turn_id",
        "speaker",
        "start",
        "end",
        "predicted_label",
        "transcript_text",
        "verification_status",
    }

    missing_columns = required_columns - set(rows[0].keys())

    if missing_columns:
        raise ValueError(
            f"Missing CSV columns: {sorted(missing_columns)}"
        )

    sections = {
        name: []
        for name in SECTION_NAMES
    }

    for row in rows:
        if row["verification_status"] != "VERIFIED":
            raise ValueError(
                f"Unverified evidence found: {row['span_id']}"
            )

        record = build_record(row)
        section = assign_section(record)
        sections[section].append(record)

    meeting_ids = {
        row["meeting_id"]
        for row in rows
    }

    if len(meeting_ids) != 1:
        raise ValueError(
            f"Expected one meeting, found: {meeting_ids}"
        )

    data = {
        "meeting_id": next(iter(meeting_ids)),
        "evidence_verification": {
            "total_spans": len(rows),
            "verified": sum(
                row["verification_status"] == "VERIFIED"
                for row in rows
            ),
            "mismatched": sum(
                row["verification_status"] != "VERIFIED"
                for row in rows
            ),
            "missing_predictions": sum(
                not row.get("predicted_label")
                for row in rows
            ),
        },
        "sections": sections,
    }

    with JSON_OUTPUT.open("w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            indent=2,
            ensure_ascii=False,
        )

    MD_OUTPUT.write_text(
        make_markdown(data),
        encoding="utf-8",
    )

    print("Client A minutes generated.")
    print("Meeting:", data["meeting_id"])
    print()

    for section in SECTION_NAMES:
        print(section, ":", len(sections[section]))

    print()
    print("Total records:", sum(
        len(items)
        for items in sections.values()
    ))

    print("JSON:", JSON_OUTPUT)
    print("Markdown:", MD_OUTPUT)


if __name__ == "__main__":
    main()



