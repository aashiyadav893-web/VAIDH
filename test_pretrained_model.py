
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification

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

print("Loading pretrained tokenizer...")

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)

print("Loading pretrained classification model...")

model = AutoModelForSequenceClassification.from_pretrained(
    MODEL_NAME,
    num_labels=len(LABELS)
)

print("\nPretrained model loaded successfully.")
print("Model:", MODEL_NAME)
print("Labels:", len(LABELS))
print("Parameters:", sum(p.numel() for p in model.parameters()))
print("Device:", "CPU" if not torch.cuda.is_available() else "CUDA")

sample = "We will send the corrected agreement tomorrow."

inputs = tokenizer(
    sample,
    return_tensors="pt",
    truncation=True,
    padding=True
)

with torch.no_grad():
    output = model(**inputs)

print("Output shape:", tuple(output.logits.shape))
print("Model test passed.")
