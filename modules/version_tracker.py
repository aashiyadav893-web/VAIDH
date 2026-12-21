
import hashlib
import json
import re
from pathlib import Path

VERSION_FILE = Path("outputs/document_versions.json")


def calculate_hash(file_path):
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(4096), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def get_logical_filename(filename):
    path = Path(filename)

    name = re.sub(
        r"_v\d+$",
        "",
        path.stem,
        flags=re.IGNORECASE
    )

    return name.lower() + path.suffix.lower()


def register_document(file_path, client_id):

    file_path = Path(file_path)

    if not file_path.exists() or not file_path.is_file():
        return {
            "status": "error",
            "message": "PDF file not found."
        }

    if file_path.suffix.lower() != ".pdf":
        return {
            "status": "error",
            "message": "Only PDF files are supported."
        }

    if not client_id or not client_id.strip():
        return {
            "status": "error",
            "message": "Client ID is required."
        }

    VERSION_FILE.parent.mkdir(parents=True, exist_ok=True)

    if VERSION_FILE.exists():
        records = json.loads(
            VERSION_FILE.read_text(encoding="utf-8")
        )
    else:
        records = []

    file_hash = calculate_hash(file_path)

    for record in records:
        if (
            record["client_id"] == client_id
            and record["hash"] == file_hash
        ):
            return {
                "status": "duplicate",
                "document_id": record["document_id"],
                "version": record["version"]
            }

    logical_name = get_logical_filename(file_path.name)

    previous_versions = [
        record["version"]
        for record in records
        if (
            record["client_id"] == client_id
            and get_logical_filename(record["filename"])
            == logical_name
        )
    ]

    version = max(previous_versions, default=0) + 1

    document_id = f"{client_id}-{file_hash[:12]}"

    records.append({
        "document_id": document_id,
        "client_id": client_id,
        "filename": file_path.name,
        "version": version,
        "hash": file_hash
    })

    VERSION_FILE.write_text(
        json.dumps(records, indent=4),
        encoding="utf-8"
    )

    return {
        "status": "registered",
        "document_id": document_id,
        "version": version
    }
