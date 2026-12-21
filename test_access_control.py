
from modules.access_control import get_accessible_documents


client_a_docs = get_accessible_documents("client_a")
client_b_docs = get_accessible_documents("client_b")

client_a_names = {doc["filename"] for doc in client_a_docs}
client_b_names = {doc["filename"] for doc in client_b_docs}

checks = {
    "Client A can access its petition":
        "petition.pdf" in client_a_names,

    "Client A can access its corrected response":
        "response_v2.pdf" in client_a_names,

    "Client A cannot access Client B private note":
        "private_note.pdf" not in client_a_names,

    "Client A cannot access Client B response":
        "response.pdf" not in client_a_names,

    "Client B can access its private note":
        "private_note.pdf" in client_b_names,

    "Client B cannot access Client A petition":
        "petition.pdf" not in client_b_names,

    "Both clients can access public English source":
        "statute-contract_source_en.pdf" in client_a_names
        and "statute-contract_source_en.pdf" in client_b_names
}

for check, passed in checks.items():
    print(f"{check}: {'PASS' if passed else 'FAIL'}")

print("\nAll checks passed:", all(checks.values()))
