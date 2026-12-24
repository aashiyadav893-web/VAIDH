
import json
import traceback
from pathlib import Path
from datetime import datetime, timezone


OUTPUT_DIR = Path("outputs/task5")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def preferred_model_request():
    raise RuntimeError(
        "Simulated failure: preferred retrieval model unavailable."
    )


def run():
    try:
        preferred_model_request()

        result = {
            "status": "success",
            "message": "Request completed."
        }

    except Exception as error:
        result = {
            "status": "limited_result",
            "message": (
                "The preferred model is unavailable. "
                "The requested operation could not be completed."
            ),
            "failed_step": "preferred_model_request",
            "error_type": type(error).__name__,
            "diagnostic": str(error),
            "timestamp_utc": datetime.now(
                timezone.utc
            ).isoformat(),
            "traceback": traceback.format_exc()
        }

    output_file = OUTPUT_DIR / "failure_diagnostic.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(result, file, indent=2)

    print(json.dumps(result, indent=2))
    print("\nDiagnostic saved:", output_file)


if __name__ == "__main__":
    run()
