
import csv
import shutil
from pathlib import Path

FILE = Path("data/task3/pair_review.csv")
BACKUP = Path("data/task3/pair_review_backup.csv")

questions = {
    "F1_Q1": "By what date did the Supreme Court direct States and Union Territories to decide on reopening Anganwadi Centres outside containment zones?",
    "F1_Q2": "What maternity benefit does the National Food Security Act, 2013 provide to pregnant and lactating women?",
    "F2_Q1": "What factors did the Court consider when examining whether the death penalty was warranted in this case?",
    "F2_Q2": "What mitigating circumstances were considered in the discussion of whether the death penalty was warranted?",
    "F3_Q1": "Why did the Court conclude that RBI directions on quarterly rests did not apply to landlords' construction loans?",
    "F3_Q2": "What interest rate restriction did the RBI prescribe in its communication dated 13 March 1976?",
    "F4_Q1": "Why did the Supreme Court set aside the High Court's decision and restore the trial court's acquittal?",
    "F4_Q2": "What principles must an appellate court follow when reviewing a trial court's acquittal?",
    "F5_Q1": "Why did the Supreme Court recommend creating dedicated High Court Benches to handle election petitions?",
    "F5_Q2": "What timeline does Section 86(7) of the Representation of the People Act, 1951 prescribe for trying an election petition?"
}

reviews = {
    "F1_Q1": {
        "7756-8497": (0, "Discusses mid-day meals and facilities, not the reopening deadline."),
        "4494-5200": (0, "Discusses maternity benefits under the Act."),
        "26627-27376": (0, "Discusses State authority but not the specific deadline."),
        "3354-4131": (0, "Provides background on the right to food."),
        "24358-25132": (0, "Discusses reopening decisions by different States."),
        "32249-33023": (1, "States the deadline of 31 January 2021.")
    },
    "F1_Q2": {
        "7756-8497": (0, "Discusses mid-day meals, not maternity benefits."),
        "4494-5200": (1, "States the maternity benefit provided to pregnant and lactating women."),
        "26627-27376": (0, "Discusses State authority over reopening centres."),
        "3354-4131": (0, "Gives background on the right to food."),
        "24358-25132": (0, "Discusses reopening Anganwadi Centres."),
        "32249-33023": (0, "Discusses the Court's reopening deadline.")
    },
    "F2_Q1": {
        "2607-3274": (1, "Describes the Trial Judge's reasons for imposing the death sentence."),
        "6738-7411": (1, "Describes the aggravating circumstances and cruelty of the crime."),
        "7238-7901": (1, "Explains the manner of the killings and the extreme cruelty involved."),
        "16861-17574": (0, "Discusses access to justice and legal aid rather than sentencing factors."),
        "20010-20656": (1, "Discusses mitigating circumstances, including poverty and lack of prior criminal involvement."),
        "568-1255": (0, "Gives the factual background rather than analysing sentencing factors.")
    },
    "F2_Q2": {
        "2607-3274": (0, "Discusses reasons for imposing the death sentence, not mitigating circumstances."),
        "6738-7411": (0, "Focuses on aggravating circumstances and the cruelty of the crime."),
        "7238-7901": (0, "Describes the manner of the killings and their extreme cruelty."),
        "16861-17574": (0, "Discusses access to justice and legal aid."),
        "20010-20656": (1, "Discusses mitigating circumstances, including age, poverty and lack of prior criminal involvement."),
        "568-1255": (0, "Provides the factual background of the case.")
    },
    "F3_Q1": {
        "13765-14461": (0, "Discusses the absence of relevant RBI circulars before an earlier Bench."),
        "7513-8236": (0, "Gives an RBI interest-rate restriction but does not explain the quarterly-rest issue."),
        "14821-15498": (1, "Explains the distinction between commercial term loans and loans to landlords for building construction."),
        "9125-9824": (0, "Discusses the statutory nature of RBI circulars, not their application to these loans."),
        "13204-13939": (0, "Discusses the earlier judgment and the meaning of term loans, without directly answering the question."),
        "14295-14991": (1, "Directly discusses why quarterly rests did not apply to landlords' construction loans.")
    },
    "F3_Q2": {
        "13765-14461": (0, "Discusses missing RBI records in an earlier case, not the specific interest rate restriction."),
        "7513-8236": (1, "Directly quotes the RBI communication prescribing a maximum interest rate of 17.5% per annum."),
        "14821-15498": (0, "Explains the distinction between commercial loans and landlords' construction loans."),
        "9125-9824": (0, "Discusses the statutory nature of RBI circulars, not the specific rate restriction."),
        "13204-13939": (0, "Discusses the earlier judgment's failure to consider RBI directions."),
        "14295-14991": (0, "Discusses the application of quarterly rests to landlords' construction loans.")
    },
    "F4_Q1": {
        "21879-22529": (1, "Highlights contradictions in witness testimony and the failure of the dying declaration to identify the accused."),
        "18004-18684": (1, "Describes inconsistencies in witness testimony that created doubt about the prosecution's account."),
        "9806-10348": (0, "Lists physical injuries but does not explain why the acquittal was restored."),
        "13662-14364": (1, "Explains appellate review principles, including the strengthened presumption of innocence."),
        "36643-37003": (0, "States the final outcome without explaining the reasons for the decision."),
        "6971-7597": (0, "Lists criminal charges but does not address why the High Court's decision was set aside.")
    },
    "F4_Q2": {
        "21879-22529": (0, "Discusses witness contradictions and the dying declaration, not general appellate review principles."),
        "18004-18684": (0, "Describes inconsistencies in witness testimony rather than the legal standard for reviewing an acquittal."),
        "9806-10348": (0, "Lists physical injuries and does not explain appellate review principles."),
        "13662-14364": (1, "Explains appellate principles, including reappreciation of evidence and the strengthened presumption of innocence."),
        "36643-37003": (0, "Gives the final outcome without explaining the principles applied by the appellate court."),
        "6971-7597": (0, "Lists criminal charges rather than appellate review principles.")
    },
    "F5_Q1": {
        "4415-5102": (1, "Explains why election disputes need to be resolved quickly because the tenure of elected bodies is relatively short."),
        "6540-7309": (1, "Explains that dedicated High Court Benches could reduce delays in deciding election petitions."),
        "0-775": (0, "Provides the case background and election details, not the reasons for dedicated benches."),
        "6024-6735": (1, "Discusses how high stakes and prolonged litigation contribute to delays in election disputes."),
        "3879-4589": (1, "Refers to the statutory six-month trial target and the need for expeditious disposal of election petitions."),
        "8166-8814": (0, "Discusses disposal of the particular election petition and counsel's conduct, not the recommendation for dedicated benches.")
    },
    "F5_Q2": {
        "4415-5102": (0, "Explains the general need for speedy election dispute resolution, not the specific statutory timeline."),
        "6540-7309": (0, "Discusses delays and dedicated High Court Benches, not the timeline prescribed by Section 86(7)."),
        "0-775": (0, "Provides the case background rather than the statutory trial timeline."),
        "6024-6735": (0, "Describes reasons for delays in election litigation, not the statutory deadline."),
        "3879-4589": (1, "Directly states that an election petition should be tried expeditiously, with an endeavour to conclude the trial within six months."),
        "8166-8814": (0, "Discusses disposal of the particular case, not the general timeline under Section 86(7).")
    }
}

if not FILE.exists():
    raise FileNotFoundError(f"CSV not found: {FILE}")

shutil.copy2(FILE, BACKUP)

with FILE.open("r", encoding="utf-8-sig", newline="") as f:
    reader = csv.DictReader(f)
    fieldnames = reader.fieldnames
    rows = list(reader)

required = {
    "question_id", "question", "case_family_id", "passage_id",
    "document_id", "start_offset", "end_offset", "passage",
    "label", "reason", "review_status"
}

if not fieldnames or not required.issubset(fieldnames):
    raise ValueError("CSV headers are missing or incorrect.")

clean_rows = []
seen = set()

for row in rows:
    qid = (row.get("question_id") or "").strip()

    if qid not in questions:
        continue

    passage_id = (row.get("passage_id") or "").strip()
    suffix = passage_id.rsplit(":", 1)[-1]

    if suffix not in reviews[qid]:
        raise ValueError(f"Unexpected passage ID: {qid} / {passage_id}")

    key = (qid, passage_id)

    if key in seen:
        raise ValueError(f"Duplicate row: {key}")

    seen.add(key)

    label, reason = reviews[qid][suffix]
    row["question"] = questions[qid]
    row["label"] = str(label)
    row["reason"] = reason
    row["review_status"] = "NOT_CHECKED"

    clean_rows.append(row)

if len(clean_rows) != 60:
    raise ValueError(
        f"Expected 60 training rows, found {len(clean_rows)}. "
        f"Original backup is available at {BACKUP}."
    )

for qid in questions:
    count = sum(1 for row in clean_rows if row["question_id"] == qid)
    if count != 6:
        raise ValueError(f"{qid} has {count} rows instead of 6.")

temp_file = FILE.with_suffix(".tmp")

with temp_file.open("w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(clean_rows)

temp_file.replace(FILE)

print("CSV repaired successfully.")
print("Training rows:", len(clean_rows))
print("Question IDs:", len(questions))
print("Backup:", BACKUP)
print("Review status remains NOT_CHECKED.")
