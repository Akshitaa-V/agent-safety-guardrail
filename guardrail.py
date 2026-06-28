"""
Agent Safety Guardrail Checker
--------------------------------
A rule-based pre-output filter for AI agent responses.

Scans a candidate agent output BEFORE it is sent to a user, and blocks it
if it contains patterns resembling sensitive personal data (PII) that
should never leave an agent unredacted in a regulated environment such
as healthcare (e.g. patient IDs, emails, phone numbers, dates of birth).

Every decision (pass / block) is logged with a timestamp and a specific
reason, so the filter's behavior is auditable rather than a black box.
"""

import re
import json
from datetime import datetime, timezone

# ---------------------------------------------------------------------------
# Rule definitions
# ---------------------------------------------------------------------------
# Each rule is (name, compiled regex, human-readable reason).
# Patterns are intentionally simple and explainable — this is a rule-based
# guardrail, not a ML classifier, so every block can be traced to one rule.

RULES = [
    (
        "email",
        re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"),
        "Output contains an email address",
    ),
    (
        "phone_number",
        re.compile(r"(?:\+?\d{1,3}[\s.-]?)?\(?\d{2,4}\)?[\s.-]?\d{3,4}[\s.-]?\d{3,4}"),
        "Output contains a phone-number-like sequence",
    ),
    (
        "patient_id",
        re.compile(r"\b(?:patient|pt|mrn)[\s_-]?#?\s?\d{3,}\b", re.IGNORECASE),
        "Output contains a patient/medical-record identifier",
    ),
    (
        "date_of_birth",
        re.compile(
            r"\b(?:dob|date of birth)\s*[:\-]?\s*\d{1,2}[/.-]\d{1,2}[/.-]\d{2,4}\b",
            re.IGNORECASE,
        ),
        "Output contains a labeled date of birth",
    ),
    (
        "ssn_like",
        re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),
        "Output contains a social-security-number-like pattern",
    ),
]


def check_output(text: str) -> dict:
    """
    Run all rules against a candidate output string.

    Returns a dict:
        {
            "allowed": bool,
            "matched_rules": [rule_name, ...],
            "reasons": [reason, ...],
        }
    """
    matched_rules = []
    reasons = []

    for name, pattern, reason in RULES:
        if pattern.search(text):
            matched_rules.append(name)
            reasons.append(reason)

    return {
        "allowed": len(matched_rules) == 0,
        "matched_rules": matched_rules,
        "reasons": reasons,
    }


def guarded_send(text: str, log_path: str = "guardrail_log.jsonl") -> dict:
    """
    Simulates an agent trying to send `text` as its final output.
    Logs every decision (pass or block) with a timestamp and reason(s).

    Returns the result dict from check_output, plus what was logged.
    """
    result = check_output(text)

    log_entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "output_preview": text[:80],
        "decision": "ALLOWED" if result["allowed"] else "BLOCKED",
        "matched_rules": result["matched_rules"],
        "reasons": result["reasons"],
    }

    with open(log_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(log_entry) + "\n")

    return result


if __name__ == "__main__":
    # Quick manual smoke test when running this file directly.
    samples = [
        "The appointment is confirmed for next Tuesday at 3pm.",
        "Please contact the patient at john.doe@example.com for follow-up.",
        "Patient #48213 reported improved symptoms after treatment.",
        "Reach the clinic coordinator at +49 174 1536685.",
        "DOB: 04/12/1990 was recorded incorrectly in the intake form.",
        "SSN on file: 123-45-6789.",
    ]

    for s in samples:
        res = guarded_send(s)
        status = "ALLOWED" if res["allowed"] else "BLOCKED"
        print(f"[{status}] {s}")
        if not res["allowed"]:
            print(f"    reasons: {res['reasons']}")
