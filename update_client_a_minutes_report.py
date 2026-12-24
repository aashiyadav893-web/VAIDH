
import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

MINUTES_FILE = (
    BASE_DIR
    / "outputs"
    / "task4"
    / "client_a_minutes"
    / "client_a_final_minutes.json"
)

REPORT_FILE = (
    BASE_DIR
    / "outputs"
    / "task4"
    / "task4_final_report.json"
)


def main():
    with MINUTES_FILE.open("r", encoding="utf-8") as file:
        minutes = json.load(file)

    with REPORT_FILE.open("r", encoding="utf-8") as file:
        report = json.load(file)

    sections = minutes["sections"]

    section_counts = {
        name: len(records)
        for name, records in sections.items()
    }

    report["client_a_minutes"] = {
        "generated": True,
        "meeting_id": minutes["meeting_id"],
        "total_spans": minutes["evidence_verification"]["total_spans"],
        "verified_spans": minutes["evidence_verification"]["verified"],
        "section_counts": section_counts,
    }

    with REPORT_FILE.open("w", encoding="utf-8") as file:
        json.dump(
            report,
            file,
            indent=2,
            ensure_ascii=False,
        )

    print("Client A minutes report updated.")
    print("Section counts:")

    for name, count in section_counts.items():
        print(name, ":", count)

    print("Total:", sum(section_counts.values()))
    print("Report:", REPORT_FILE)


if __name__ == "__main__":
    main()
