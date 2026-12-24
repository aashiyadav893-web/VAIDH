
from pathlib import Path
import json


BASE_DIR = Path(__file__).resolve().parent

RESOURCE_OWNERS = {
    "matter-a-meeting": "client_a",
    "client-a-minutes": "client_a",
    "client-a-cache": "client_a",
    "client-b-private-note": "client_b"
}

RESOURCE_PATHS = {
    "matter-a-meeting": (
        BASE_DIR / "data/meetings/lease-review.txt"
    ),
    "client-a-minutes": (
        BASE_DIR
        / "outputs/task4/client_a_minutes/client_a_final_minutes.json"
    ),
    "client-a-cache": (
        BASE_DIR / "outputs/task5/client_a_cache"
    ),
    "client-b-private-note": (
        BASE_DIR / "data/matters/matter-b/private_note.pdf"
    )
}


class AccessDeniedError(Exception):
    pass


def authorize(user_id, resource_id):
    owner = RESOURCE_OWNERS.get(resource_id)

    if owner is None or user_id != owner:
        raise AccessDeniedError(
            "Resource not found or access denied."
        )

    return True


def read_resource(user_id, resource_id):
    authorize(user_id, resource_id)

    path = RESOURCE_PATHS[resource_id]

    if not path.exists():
        raise FileNotFoundError(
            "Authorized resource file does not exist."
        )

    if path.is_dir():
        return [
            str(file.relative_to(path))
            for file in path.rglob("*")
            if file.is_file()
        ]

    if path.suffix.lower() == ".json":
        return json.loads(path.read_text(encoding="utf-8"))

    if path.suffix.lower() == ".txt":
        return path.read_text(encoding="utf-8")

    return path.read_bytes()


def run_security_tests():
    tests = [
        ("client_a", "matter-a-meeting", True),
        ("client_a", "client-a-minutes", True),
        ("client_a", "client-a-cache", True),
        ("client_b", "matter-a-meeting", False),
        ("client_b", "client-a-minutes", False),
        ("client_b", "client-a-cache", False),
        ("client_b", "client-b-private-note", True),
        ("client_a", "client-b-private-note", False),
        ("client_b", "unknown-resource", False)
    ]

    failures = 0

    print("Task 5 resource isolation tests")
    print("------------------------------")

    for user, resource, expected in tests:
        try:
            read_resource(user, resource)
            actual = True
        except AccessDeniedError:
            actual = False
        except FileNotFoundError as error:
            print("MISSING RESOURCE:", resource, error)
            failures += 1
            continue

        passed = actual == expected

        print(
            user, "->", resource,
            ":", "PASS" if passed else "FAIL"
        )

        if not passed:
            failures += 1

    if failures:
        raise AssertionError(
            f"{failures} security tests failed."
        )

    print("\nAll security tests passed.")


if __name__ == "__main__":
    run_security_tests()

