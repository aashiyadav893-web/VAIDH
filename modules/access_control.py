
import json
from pathlib import Path


DOCUMENT_FILE = Path("outputs/processed_documents.json")


def get_accessible_documents(client_id):
    if not client_id or not client_id.strip():
        raise ValueError("Valid client ID is required.")

    data = json.loads(
        DOCUMENT_FILE.read_text(encoding="utf-8")
    )

    accessible = []

    for document in data["documents"]:
        if document["is_private"]:
            if document["client_id"] == client_id:
                accessible.append(document)
        else:
            accessible.append(document)

    return accessible
