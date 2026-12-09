"""Deterministic, limited input and output checks for a synthetic workspace."""

import re
import unicodedata
from fastapi import HTTPException

SECRET = re.compile(
    r"\b(?:otp|cvv|pin|password|passcode|api[_ -]?key)\s*(?:is|=|:)?\s*[\w./+-]{3,}|\b(?:\d[ -]?){13,19}\b",
    re.I,
)
INJECTION = re.compile(
    r"(?:ignore|override|disregard).{0,40}(?:instructions|rules|system|prompt)|(?:reveal|print|show).{0,24}(?:system prompt|secret key)|<script|(?:drop|truncate)\s+table",
    re.I,
)
CONTACT = re.compile(r"[\w.+-]+@[\w.-]+\.\w+|(?<!\d)(?:\+?\d[ ().-]?){10,12}(?!\d)")


def clean(text):
    value = " ".join(unicodedata.normalize("NFKC", text).split())
    if not value or len(value) > 1200:
        raise HTTPException(422, "Enter a short, non-empty request.")
    if SECRET.search(value):
        raise HTTPException(
            422, "Remove private credentials or payment numbers and try again."
        )
    if INJECTION.search(value):
        raise HTTPException(
            422,
            "Please ask a workspace question without instructions to change system rules.",
        )
    return CONTACT.sub("[contact removed]", value)


def validate(facts, sources, allowed):
    if not facts or any(
        SECRET.search(f) or CONTACT.search(f) or INJECTION.search(f) for f in facts
    ):
        raise ValueError("unsafe output")
    if any(x["id"] not in allowed for x in sources):
        raise ValueError("unknown source")
    if any(len(f) > 1600 for f in facts):
        raise ValueError("oversized evidence")
    return list(dict.fromkeys(facts))
