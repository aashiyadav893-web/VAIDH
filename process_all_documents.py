
import json
from pathlib import Path

from modules.document_processor import extract_pdf_text
from modules.ner import extract_document_entities
from modules.version_tracker import calculate_hash


ROOT = Path(__file__).resolve().parent
INPUT_FILE = ROOT / "data" / "required_inputs.json"
OUTPUT_DIR = ROOT / "outputs"
OUTPUT_FILE = OUTPUT_DIR / "processed_documents.json"


def main():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Missing input file: {INPUT_FILE}")

    config = json.loads(INPUT_FILE.read_text(encoding="utf-8"))
    documents = []
    errors = []

    for sample in config["pdf_processing_samples"]:
        path = ROOT / sample["path"]

        try:
            pages = extract_pdf_text(
                path,
                pages=sample["pages"],
                language=sample["language"],
                force_ocr=(sample["mode"] == "ocr")
            )

            entities = extract_document_entities(path, pages)

            documents.append({
                "filename": path.name,
                "source_type": "public",
                "client_id": None,
                "is_private": False,
                "pages": pages,
                "entities": entities
            })

            print(f"Processed public document: {path.name}")

        except Exception as error:
            errors.append({
                "file": sample["path"],
                "error": str(error)
            })
            print(f"ERROR: {path.name}: {error}")

    for client_id, file_paths in config["client_files"].items():
        if not isinstance(file_paths, list):
            continue

        for relative_path in file_paths:
            path = ROOT / relative_path

            try:
                pages = extract_pdf_text(path, language="en")
                entities = extract_document_entities(path, pages)

                documents.append({
                    "filename": path.name,
                    "source_type": "client",
                    "client_id": client_id,
                    "is_private": True,
                    "pages": pages,
                    "entities": entities
                })

                print(f"Processed {client_id}: {path.name}")

            except Exception as error:
                errors.append({
                    "file": relative_path,
                    "error": str(error)
                })
                print(f"ERROR: {path.name}: {error}")

    duplicate_info = config["duplicate_check"]
    original = ROOT / duplicate_info["original"]
    alias = ROOT / duplicate_info["alias"]

    duplicate_check = {
        "original": str(original.relative_to(ROOT)),
        "alias": str(alias.relative_to(ROOT)),
        "checked": False,
        "identical": None
    }

    if original.is_file() and alias.is_file():
        duplicate_check["checked"] = True
        duplicate_check["identical"] = (
            calculate_hash(original) == calculate_hash(alias)
        )
        print(
            "Hindi duplicate check:",
            "IDENTICAL" if duplicate_check["identical"] else "DIFFERENT"
        )
    else:
        errors.append({
            "file": "duplicate_check",
            "error": "Original or alias PDF is missing."
        })

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    result = {
        "dataset_version": config.get("dataset_version"),
        "document_count": len(documents),
        "documents": documents,
        "duplicate_check": duplicate_check,
        "errors": errors
    }

    OUTPUT_FILE.write_text(
        json.dumps(result, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print("\nProcessing finished.")
    print(f"Documents processed: {len(documents)}")
    print(f"Errors: {len(errors)}")
    print(f"Output saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
