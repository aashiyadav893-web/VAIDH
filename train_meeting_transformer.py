
import json
import random
from pathlib import Path

import numpy as np
import pandas as pd
import torch

from sklearn.metrics import (
    accuracy_score,
    f1_score,
    classification_report
)

from torch.utils.data import Dataset

from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification,
    DataCollatorWithPadding,
    Trainer,
    TrainingArguments,
    set_seed
)


BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "outputs/task4/transformer"

TRAIN_FILE = BASE_DIR / "outputs/task4/train_contextual.jsonl"
DEV_FILE = BASE_DIR / "outputs/task4/dev_contextual.jsonl"

MODEL_NAME = "distilbert-base-uncased"

LABELS = [
    "ACTION_ITEM",
    "DEADLINE",
    "DECISION",
    "DOCUMENT_STATUS",
    "FACT",
    "LEGAL_INTERPRETATION",
    "LEGAL_REFERENCE",
    "OPEN_QUESTION",
    "OTHER",
    "RECOMMENDATION",
    "RISK",
    "SCHEDULED_EVENT"
]

LABEL_TO_ID = {
    label: index
    for index, label in enumerate(LABELS)
}

ID_TO_LABEL = {
    index: label
    for label, index in LABEL_TO_ID.items()
}

SEED = 42
MAX_LENGTH = 256


class MeetingDataset(Dataset):

    def __init__(self, records, tokenizer):
        self.records = records
        self.tokenizer = tokenizer

    def __len__(self):
        return len(self.records)

    def __getitem__(self, index):
        row = self.records[index]

        text = row["context"]

        encoded = self.tokenizer(
            text,
            truncation=True,
            max_length=MAX_LENGTH
        )

        encoded["labels"] = LABEL_TO_ID[row["label"]]

        return encoded


def load_records(path):
    records = []

    with path.open("r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                records.append(json.loads(line))

    return records


def calculate_metrics(prediction):
    logits, true_labels = prediction
    predicted_labels = np.argmax(logits, axis=1)

    return {
        "accuracy": accuracy_score(
            true_labels,
            predicted_labels
        ),
        "macro_f1": f1_score(
            true_labels,
            predicted_labels,
            labels=list(range(len(LABELS))),
            average="macro",
            zero_division=0
        )
    }


def main():
    set_seed(SEED)
    random.seed(SEED)
    np.random.seed(SEED)
    torch.manual_seed(SEED)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("Loading training data...")
    train_records = load_records(TRAIN_FILE)

    print("Loading development data...")
    dev_records = load_records(DEV_FILE)

    for name, records in [
        ("train", train_records),
        ("dev", dev_records)
    ]:
        if not records:
            raise ValueError(f"{name} dataset is empty.")

        for row in records:
            if row["label"] not in LABEL_TO_ID:
                raise ValueError(
                    f"Unknown label: {row['label']}"
                )

            if not row.get("context"):
                raise ValueError(
                    f"Missing context in {name} dataset."
                )

    print("Training spans:", len(train_records))
    print("Development spans:", len(dev_records))

    train_meetings = {
        row["meeting_id"] for row in train_records
    }

    dev_meetings = {
        row["meeting_id"] for row in dev_records
    }

    overlap = train_meetings.intersection(dev_meetings)

    if overlap:
        raise ValueError(
            f"Training and development meetings overlap: {overlap}"
        )

    print("Training meetings:", len(train_meetings))
    print("Development meetings:", len(dev_meetings))

    print("\nLoading pretrained tokenizer...")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)

    print("Loading pretrained classification model...")
    model = AutoModelForSequenceClassification.from_pretrained(
        MODEL_NAME,
        num_labels=len(LABELS),
        id2label=ID_TO_LABEL,
        label2id=LABEL_TO_ID
    )

    initial_parameter = next(
        model.parameters()
    ).detach().cpu().clone()

    train_dataset = MeetingDataset(
        train_records,
        tokenizer
    )

    dev_dataset = MeetingDataset(
        dev_records,
        tokenizer
    )

    data_collator = DataCollatorWithPadding(
        tokenizer=tokenizer
    )

    training_args = TrainingArguments(
        output_dir=str(OUTPUT_DIR / "checkpoints"),
        num_train_epochs=5,
        per_device_train_batch_size=8,
        per_device_eval_batch_size=16,
        learning_rate=2e-5,
        weight_decay=0.01,
        warmup_ratio=0.1,
        eval_strategy="epoch",
        save_strategy="epoch",
        logging_strategy="steps",
        logging_steps=50,
        load_best_model_at_end=True,
        metric_for_best_model="macro_f1",
        greater_is_better=True,
        save_total_limit=2,
        report_to="none",
        seed=SEED,
        data_seed=SEED,
        use_cpu=True
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=dev_dataset,
        data_collator=data_collator,
        compute_metrics=calculate_metrics
    )

    print("\nStarting pretrained model fine-tuning...")

    train_result = trainer.train()

    best_model = trainer.model

    final_parameter = next(
        best_model.parameters()
    ).detach().cpu()

    weights_changed = not torch.equal(
        initial_parameter,
        final_parameter
    )

    if not weights_changed:
        raise RuntimeError(
            "Model weights did not change during training."
        )

    print("\nEvaluating best development checkpoint...")

    evaluation = trainer.evaluate()

    predictions = trainer.predict(dev_dataset)

    predicted_ids = np.argmax(
        predictions.predictions,
        axis=1
    )

    predicted_labels = [
        ID_TO_LABEL[int(value)]
        for value in predicted_ids
    ]

    actual_labels = [
        row["label"]
        for row in dev_records
    ]

    prediction_rows = []

    for row, predicted_label in zip(
        dev_records,
        predicted_labels
    ):
        prediction_rows.append({
            "meeting_id": row["meeting_id"],
            "span_id": row["span_id"],
            "turn_id": row["turn_id"],
            "text": row["text"],
            "actual_label": row["label"],
            "predicted_label": predicted_label
        })

    pd.DataFrame(prediction_rows).to_csv(
        OUTPUT_DIR / "dev_predictions.csv",
        index=False
    )

    report = classification_report(
        actual_labels,
        predicted_labels,
        labels=LABELS,
        output_dict=True,
        zero_division=0
    )

    metrics = {
        "model": MODEL_NAME,
        "training_spans": len(train_records),
        "development_spans": len(dev_records),
        "training_meetings": len(train_meetings),
        "development_meetings": len(dev_meetings),
        "epochs_configured": 5,
        "best_checkpoint": trainer.state.best_model_checkpoint,
        "best_development_macro_f1": evaluation.get(
            "eval_macro_f1"
        ),
        "development_accuracy": accuracy_score(
            actual_labels,
            predicted_labels
        ),
        "weights_changed": weights_changed,
        "training_metrics": train_result.metrics,
        "evaluation_metrics": evaluation,
        "per_class_metrics": report,
        "labels": LABELS
    }

    trainer.save_model(
        str(OUTPUT_DIR / "best_model")
    )

    tokenizer.save_pretrained(
        str(OUTPUT_DIR / "best_model")
    )

    with (OUTPUT_DIR / "training_metrics.json").open(
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            metrics,
            file,
            indent=2,
            ensure_ascii=False
        )

    print("\nFINE-TUNING COMPLETED")
    print("---------------------")
    print("Best development Macro-F1:",
          metrics["best_development_macro_f1"])
    print("Development accuracy:",
          metrics["development_accuracy"])
    print("Weights changed:", weights_changed)
    print("Best checkpoint:",
          trainer.state.best_model_checkpoint)
    print("Saved model:", OUTPUT_DIR / "best_model")
    print("Saved metrics:", OUTPUT_DIR / "training_metrics.json")
    print("Saved predictions:", OUTPUT_DIR / "dev_predictions.csv")


if __name__ == "__main__":
    main()
