
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

CLIENT_FILES = {
    "client_a": [
        BASE_DIR / "data/meetings/lease-review.txt",
        BASE_DIR / "outputs/task4/client_a_minutes/client_a_final_minutes.json",
        BASE_DIR / "outputs/task4/client_a_minutes/client_a_final_minutes.md"
    ],
    "client_b": [
        BASE_DIR / "data/matters/matter-b/private_note.pdf"
    ]
}


def can_access(user, resource_owner):
    return user == resource_owner


def test_access():
    tests = [
        ("client_a", "client_a", True),
        ("client_b", "client_a", False),
        ("client_b", "client_b", True),
        ("client_a", "client_b", False)
    ]

    print("Meeting access isolation tests")
    print("------------------------------")

    failures = 0

    for user, owner, expected in tests:
        actual = can_access(user, owner)

        status = "PASS" if actual == expected else "FAIL"

        if status == "FAIL":
            failures += 1

        print(
            f"{user} -> {owner}: "
            f"{status} (access={actual})"
        )

    print("\nFile existence checks")

    for owner, paths in CLIENT_FILES.items():
        for path in paths:
            status = "EXISTS" if path.exists() else "MISSING"
            print(owner, ":", path.name, ":", status)

    if failures:
        raise AssertionError(
            f"{failures} access isolation tests failed."
        )

    print("\nAll access isolation tests passed.")


if __name__ == "__main__":
    test_access()
