
import json
from pathlib import Path

file_path = Path("outputs/document_versions.json")

records = json.loads(
    file_path.read_text(encoding="utf-8")
)

v1 = next(
    r for r in records
    if r["filename"] == "response_v1.pdf"
)

v2 = next(
    r for r in records
    if r["filename"] == "response_v2.pdf"
)

client_b = next(
    r for r in records
    if r["filename"] == "private_note.pdf"
)

checks = {
    "Client A version 1": v1["version"] == 1,
    "Client A version 2": v2["version"] == 2,
    "Corrected version supersedes original":
        v2.get("supersedes") == v1["document_id"],
    "Original is not current":
        v1.get("is_current") is False,
    "Corrected version is current":
        v2.get("is_current") is True,
    "Client B remains separate":
        client_b["client_id"] == "client_b"
}

for name, passed in checks.items():
    print(f"{name}: {'PASS' if passed else 'FAIL'}")

print("\nAll checks passed:", all(checks.values()))
