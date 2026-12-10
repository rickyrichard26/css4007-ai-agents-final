"""Tests for the evaluation script logic (no real API is called)."""
import json

import pytest

from evaluation.run_eval import load_cases, main, majority_verdict, run_case, score_rows
from src.errors import LLMError


def fake_result(verdict="phishing", score=90):
    return {"verdict": verdict, "risk_score": score, "red_flags": [],
            "explanation": "x", "recommended_action": "y"}


CASE = {"id": "c1", "expected": "phishing", "email": {"body": "hello"}}


def test_run_case_collects_one_run_per_repeat():
    runs = run_case(CASE, lambda email: fake_result(), repeats=3, sleep=lambda s: None)
    assert [r["verdict"] for r in runs] == ["phishing"] * 3


def test_run_case_records_error_instead_of_crashing():
    def failing(email):
        raise LLMError("timeout")

    runs = run_case(CASE, failing, repeats=2, sleep=lambda s: None)
    assert [r["verdict"] for r in runs] == ["ERROR", "ERROR"]
    assert "timeout" in runs[0]["error"]


def test_majority_verdict_picks_the_most_common_answer():
    runs = [{"verdict": "suspicious"}, {"verdict": "phishing"}, {"verdict": "phishing"}]
    assert majority_verdict(runs) == "phishing"


def test_majority_verdict_ignores_errors_and_handles_all_errors():
    assert majority_verdict([{"verdict": "ERROR"}, {"verdict": "legitimate"}]) == "legitimate"
    assert majority_verdict([{"verdict": "ERROR"}]) == "ERROR"


def test_score_rows_counts_exact_risky_safe_errors_and_confusion():
    rows = [
        {"expected": "phishing", "predicted": "phishing"},      # exact
        {"expected": "suspicious", "predicted": "phishing"},    # not exact, risky-vs-safe ok
        {"expected": "legitimate", "predicted": "suspicious"},  # wrong on both
        {"expected": "legitimate", "predicted": "ERROR"},       # error
    ]
    s = score_rows(rows)
    assert (s["n"], s["exact"], s["risky_safe"], s["errors"]) == (4, 1, 2, 1)
    assert s["confusion"]["suspicious"]["phishing"] == 1


def test_load_cases_rejects_invalid_label(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text(json.dumps([{"id": "x", "expected": "dangerous", "email": {"body": "a"}}]))
    with pytest.raises(ValueError, match="invalid expected label"):
        load_cases(path)


def test_load_cases_rejects_duplicate_ids(tmp_path):
    case = {"id": "x", "expected": "phishing", "email": {"body": "a"}}
    path = tmp_path / "dup.json"
    path.write_text(json.dumps([case, case]))
    with pytest.raises(ValueError, match="duplicated"):
        load_cases(path)


def test_shipped_eval_set_is_valid_and_has_held_out_cases():
    cases = load_cases()
    assert len(cases) >= 20
    assert any(not c.get("tuned") for c in cases)


def test_main_writes_report_with_held_out_section(tmp_path):
    out = tmp_path / "results.md"
    main(["--delay", "0"], analyze=lambda email: fake_result("phishing", 95),
         sleep=lambda s: None, output=out)
    text = out.read_text(encoding="utf-8")
    assert "held-out" in text
    assert "Confusion matrix" in text
    assert "Failure analysis" in text


def test_main_can_write_the_report_to_a_custom_path(tmp_path):
    custom = tmp_path / "custom.md"
    default = tmp_path / "default.md"
    main(["--delay", "0", "--output", str(custom)], analyze=lambda email: fake_result(),
         sleep=lambda s: None, output=default)
    assert custom.exists()
    assert not default.exists()      # the default report was not touched