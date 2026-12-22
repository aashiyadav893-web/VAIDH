
import csv
import shutil
from pathlib import Path

FILE = Path("data/task3/dev_pair_review.csv")
BACKUP = Path("data/task3/dev_pair_review_backup.csv")

questions = {
    "DEV_Q1": "On what basis was seniority determined for promotion from Assistant Grade-II?",
    "DEV_Q2": "Why were respondents 2 to 9 considered eligible for promotion before the appellant?",
    "DEV_Q3": "Why did the Court reject the lower courts' reliance on promissory estoppel?"
}

reviews = {
    "DEV_Q1": {
        "2185-2881": (1, "Explains that seniority in Assistant Grade-II depended on the date of advice from the Public Service Commission."),
        "0-784": (0, "Provides appointment and seniority background but does not directly explain the basis for determining seniority.")
    },
    "DEV_Q2": {
        "1687-2350": (1, "Explains that respondents completed probation earlier and consequently became eligible for promotion earlier."),
        "5440-5899": (0, "Discusses the final order and probation rule rather than explaining why respondents became eligible earlier.")
    },
    "DEV_Q3": {
        "12342-13064": (1, "Discusses the lower courts' reliance on promissory estoppel and explains why that reasoning was unsustainable."),
        "2210-2941": (0, "Describes rules concerning reservation of plots, not the promissory estoppel issue.")
    }
}

if not FILE.exists():
    raise FileNotFoundError(FILE)

shutil.copy2(FILE, BACKUP)

with FILE.open("r", encoding="utf-8-sig", newline="") as f:
    reader = csv.DictReader(f)
    fieldnames = reader.fieldnames
    original_rows = list(reader)

required = [
    "question_id", "question", "case_family_id", "passage_id",
    "document_id", "start_offset", "end_offset", "passage",
    "label", "reason", "review_status"
]

if not fieldnames or not all(c in fieldnames for c in required):
    raise ValueError("CSV header is missing required columns.")

clean_rows = []
seen = set()

for row in original_rows:
    if not isinstance(row, dict):
        continue

    qid = (row.get("question_id") or "").strip()
    passage_id = (row.get("passage_id") or "").strip()
    passage = (row.get("passage") or "").strip()

    if qid not in reviews or not passage_id or not passage:
        continue

    passage_end = passage_id.rsplit(":", 1)[-1]

    if passage_end not in reviews[qid]:
        continue

    key = (qid, passage_id)

    if key in seen:
        continue

    label, reason = reviews[qid][passage_end]

    row["question"] = questions[qid]
    row["label"] = str(label)
    row["reason"] = reason
    row["review_status"] = "NOT_CHECKED"

    clean_rows.append(row)
    seen.add(key)

if len(clean_rows) != 6:
    raise ValueError(
        f"Expected 6 rows but found {len(clean_rows)}. "
        f"Original backup: {BACKUP}"
    )

with FILE.open("w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=required)
    writer.writeheader()
    writer.writerows(clean_rows)

print("Validation CSV repaired successfully.")
print("Validation rows:", len(clean_rows))
print("Question IDs:", len(set(r["question_id"] for r in clean_rows)))
print("Backup:", BACKUP)
print("Review status remains NOT_CHECKED.")

