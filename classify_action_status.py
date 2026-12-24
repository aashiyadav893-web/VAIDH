
import re


TENTATIVE_PATTERNS = [
    r"\bmight\b",
    r"\bmaybe\b",
    r"\bcould\b",
    r"\bperhaps\b",
    r"\bsuggest(?:s|ed|ing)?\b",
    r"\bconsider\b",
    r"\bpropose(?:s|d|ing)?\b",
]

CANCELLED_PATTERNS = [
    r"\bcancelled\b",
    r"\bcanceled\b",
    r"\bwithdrawn\b",
    r"\bno longer\b",
]

REVISED_PATTERNS = [
    r"\binstead\b",
    r"\brevised\b",
    r"\brather than\b",
    r"\bchange(?:d)?\b",
]

COMMITMENT_PATTERNS = [
    r"\bi will\b",
    r"\bwe will\b",
    r"\bmust\b",
    r"\bwill send\b",
    r"\bplease send\b",
    r"\bagreed to\b",
    r"\bresponsible for\b",
]


def matches(text, patterns):
    return any(
        re.search(pattern, text, re.IGNORECASE)
        for pattern in patterns
    )


def classify_action_status(text):
    if matches(text, CANCELLED_PATTERNS):
        return "CANCELLED"

    if matches(text, REVISED_PATTERNS):
        return "REVISED"

    if matches(text, TENTATIVE_PATTERNS):
        return "TENTATIVE"

    if matches(text, COMMITMENT_PATTERNS):
        return "COMMITTED"

    return "REQUIRES_CONFIRMATION"


if __name__ == "__main__":
    examples = [
        "I will send the agreement tomorrow.",
        "We might consider filing an appeal.",
        "The earlier deadline was cancelled.",
        "Please send the corrected document instead.",
        "The team discussed the next steps."
    ]

    for example in examples:
        print(example)
        print("Status:", classify_action_status(example))
        print()
