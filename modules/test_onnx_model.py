
from transformers import AutoTokenizer
from optimum.onnxruntime import ORTModelForFeatureExtraction

MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)

model = ORTModelForFeatureExtraction.from_pretrained(
    MODEL_NAME,
    export=True
)

inputs = tokenizer(
    "Employee forced to retire",
    return_tensors="pt"
)

outputs = model(**inputs)

print("ONNX model loaded successfully")
print("Output shape:", outputs.last_hidden_state.shape)
