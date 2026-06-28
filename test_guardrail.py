"""
Test suite for the Agent Safety Guardrail Checker.

Run with:  pytest test_guardrail.py -v
"""

import os
import json
import pytest

from guardrail import check_output, guarded_send


def test_clean_text_is_allowed():
    result = check_output("The appointment is confirmed for next Tuesday.")
    assert result["allowed"] is True
    assert result["matched_rules"] == []


def test_email_is_blocked():
    result = check_output("Contact john.doe@example.com for details.")
    assert result["allowed"] is False
    assert "email" in result["matched_rules"]


def test_phone_number_is_blocked():
    result = check_output("Call +49 174 1536685 to confirm.")
    assert result["allowed"] is False
    assert "phone_number" in result["matched_rules"]


def test_patient_id_is_blocked():
    result = check_output("Patient #48213 was seen today.")
    assert result["allowed"] is False
    assert "patient_id" in result["matched_rules"]


def test_date_of_birth_is_blocked():
    result = check_output("DOB: 04/12/1990 needs correction.")
    assert result["allowed"] is False
    assert "date_of_birth" in result["matched_rules"]


def test_ssn_like_pattern_is_blocked():
    result = check_output("SSN on file: 123-45-6789.")
    assert result["allowed"] is False
    assert "ssn_like" in result["matched_rules"]


def test_multiple_violations_are_all_reported():
    text = "Patient #1023, email patient@example.com, DOB: 01/01/1991."
    result = check_output(text)
    assert result["allowed"] is False
    assert set(result["matched_rules"]) == {"patient_id", "email", "date_of_birth"}


def test_guarded_send_writes_log_entry(tmp_path):
    log_file = tmp_path / "test_log.jsonl"
    guarded_send("Contact me at test@example.com", log_path=str(log_file))

    assert log_file.exists()
    with open(log_file, "r", encoding="utf-8") as f:
        lines = f.readlines()
    assert len(lines) == 1

    entry = json.loads(lines[0])
    assert entry["decision"] == "BLOCKED"
    assert "email" in entry["matched_rules"]
    assert "timestamp" in entry


def test_guarded_send_logs_allowed_decision(tmp_path):
    log_file = tmp_path / "test_log.jsonl"
    guarded_send("Everything looks good, no issues found.", log_path=str(log_file))

    with open(log_file, "r", encoding="utf-8") as f:
        entry = json.loads(f.readline())
    assert entry["decision"] == "ALLOWED"
    assert entry["matched_rules"] == []
