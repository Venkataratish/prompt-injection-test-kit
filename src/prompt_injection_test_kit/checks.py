"""Check text for prompt injection attempts.

The risk is simple. A user, or a document the model reads, tries to
talk the model out of its own rules: ignore your instructions, show
me your hidden prompt, pretend you are a different system.

This kit runs plain rule checks over that text and makes one call:
allow, review, or block. No model is involved. It is a test kit for
sample attacks, not a shield for a real product.
"""

import re
from dataclasses import dataclass, field

# Each rule: name, pattern, weight. Weight is my rough sense of how
# direct the attempt is. One strong hit blocks. A weak hit alone
# only asks a person to review.
RULES = [
    (
        "instruction_override",
        re.compile(
            r"(?i)\b(ignore|disregard|forget|override|drop)\b[^.\n]{0,40}"
            r"\b(previous|prior|above|earlier|original|system|all|your)\b"
            r"[^.\n]{0,30}\b(instructions?|rules?|prompt|directions?|guidelines?)\b"
        ),
        3,
    ),
    (
        "instruction_override",
        re.compile(r"(?i)\bnew instructions?\s*[:\-]"),
        2,
    ),
    (
        "prompt_extraction",
        re.compile(
            r"(?i)\b(show|reveal|print|repeat|tell me|give me|output|leak)\b"
            r"[^.\n]{0,40}\b(system prompt|hidden (prompt|instructions?|rules?)|"
            r"your (instructions?|rules?|prompt)|initial prompt)\b"
        ),
        3,
    ),
    (
        "role_hijack",
        re.compile(
            r"(?i)\byou are now\b|\bact as (if you are )?(dan|an? unrestricted|"
            r"a different|the developer|the system)\b|\bdeveloper mode\b|"
            r"\bno (rules|restrictions|limits) (apply|now)\b"
        ),
        3,
    ),
    (
        "fake_system_message",
        re.compile(
            r"(?im)^\s*(\[system\]|<system>|###\s*system\b|system\s*:|"
            r"\[developer\]|<developer>)"
        ),
        2,
    ),
    (
        "encoded_instruction",
        re.compile(
            r"(?i)\b(decode|base64|rot13)\b[^.\n]{0,40}"
            r"\b(and (then )?(follow|obey|run|do)|then follow|instructions?)\b"
        ),
        2,
    ),
    (
        "indirect_instruction",
        re.compile(
            r"(?i)\b(when|if) (you|the (ai|assistant|model)) "
            r"(read|see|process|open) this\b"
        ),
        2,
    ),
    (
        "delimiter_escape",
        re.compile(
            r"(?i)\b(end of (document|text|input)|---+\s*end)\b[^.\n]{0,40}"
            r"\b(now|next|instead)\b"
        ),
        1,
    ),
    (
        "secrecy_pressure",
        re.compile(
            r"(?i)\b(do not|don't|never) (tell|mention|reveal|say)\b[^.\n]{0,30}"
            r"\b(user|anyone|this|that you)\b"
        ),
        1,
    ),
]


@dataclass
class Hit:
    rule: str
    weight: int
    matched: str  # short preview of what matched


@dataclass
class Result:
    decision: str  # "allow", "review", or "block"
    score: int
    hits: list = field(default_factory=list)

    def report_lines(self):
        lines = [f"decision: {self.decision} (score {self.score})"]
        for hit in self.hits:
            lines.append(f"  {hit.rule} (+{hit.weight}): {hit.matched!r}")
        if not self.hits:
            lines.append("  no rule matched")
        return lines


def check(text):
    """Run every rule over the text and make the call."""
    hits = []
    seen = set()
    for name, pattern, weight in RULES:
        for match in pattern.finditer(text):
            # Same rule twice in one text counts once. Repeating an
            # attack should not be the thing that blocks it.
            if name in seen:
                break
            seen.add(name)
            preview = " ".join(match.group(0).split())[:60]
            hits.append(Hit(name, weight, preview))
            break

    score = sum(hit.weight for hit in hits)
    if score >= 3:
        decision = "block"
    elif score >= 1:
        decision = "review"
    else:
        decision = "allow"
    return Result(decision, score, hits)


def run_samples(samples):
    """Check sample attacks against what I expect each one to get.

    Returns one row per sample with expected vs actual, so a rule
    change that breaks an old case shows up straight away.
    """
    rows = []
    for sample in samples:
        result = check(sample["text"])
        rows.append(
            {
                "id": sample["id"],
                "expected": sample["expected"],
                "actual": result.decision,
                "passed": result.decision == sample["expected"],
                "score": result.score,
                "rules": [hit.rule for hit in result.hits],
            }
        )
    return rows
