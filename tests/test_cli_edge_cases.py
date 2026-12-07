"""Edge-case tests for src/cli.py. No real API is called.

A fake `analyze` function replaces the real pipeline, except where the input is
invalid and the real validation stops the request before any model call.
"""
import io
import json
import sys

import pytest

from src.cli import main
from src.errors import LLMConfigError, LLMError, OutputError

RESULT = {
    "verdict": "phishing",
    "risk_score": 92,
    "red_flags": [{"type": "urgency", "evidence": "account will be suspended"}],
    "explanation": "This email pressures the reader to act quickly.",
    "recommended_action": "Do not click the link. Delete the email.",
}


def recording_analyze(store):
    """Fake pipeline that remembers the email it received."""
    def analyze(email):
        store.append(email)
        return RESULT
    return analyze


def raising(error):
    def analyze(email):
        raise error
    return analyze


# --- input sources ------------------------------------------------------------

def test_body_is_read_from_stdin_when_no_body_option_is_given(monkeypatch):
    monkeypatch.setattr(sys, "stdin", io.StringIO("Verify your password now"))
    received = []
    assert main([], analyze=recording_analyze(received)) == 0
    assert received[0]["body"] == "Verify your password now"


def test_body_option_wins_over_stdin(monkeypatch):
    monkeypatch.setattr(sys, "stdin", io.StringIO("from stdin"))
    received = []
    main(["--body", "from option"], analyze=recording_analyze(received))
    assert received[0]["body"] == "from option"


def test_sender_and_subject_options_are_passed_on():
    received = []
    main(["--sender", "a@b.com", "--subject", "Hi", "--body", "text"],
         analyze=recording_analyze(received))
    assert received[0] == {"sender": "a@b.com", "subject": "Hi", "body": "text"}


def test_no_input_on_an_interactive_terminal_is_an_input_error(monkeypatch, capsys):
    class FakeTerminal:
        def isatty(self):
            return True

        def read(self):
            raise AssertionError("must not read from an interactive terminal")

    monkeypatch.setattr(sys, "stdin", FakeTerminal())
    assert main([]) == 2
    assert "empty" in capsys.readouterr().err


def test_non_ascii_text_in_a_file_is_passed_through_unchanged(tmp_path):
    email = {"sender": "dewi@kampus.ac.id", "subject": "Rapat",
             "body": "Halo tim, rapat jam 3 sore \u2615. Terima kasih!"}
    path = tmp_path / "mail.json"
    path.write_text(json.dumps(email, ensure_ascii=False), encoding="utf-8")
    received = []
    assert main(["--file", str(path)], analyze=recording_analyze(received)) == 0
    assert received[0]["body"] == email["body"]


# --- invalid files ------------------------------------------------------------

def test_broken_json_file_is_an_input_error(tmp_path, capsys):
    path = tmp_path / "broken.json"
    path.write_text('{"body": ', encoding="utf-8")
    assert main(["--file", str(path)]) == 2
    assert "not valid JSON" in capsys.readouterr().err


@pytest.mark.parametrize("content", ["[1, 2, 3]", '"just text"', "42", "null"])
def test_json_that_is_not_an_object_is_an_input_error(tmp_path, capsys, content):
    # The real validation rejects this before any model call is made.
    path = tmp_path / "wrong-shape.json"
    path.write_text(content, encoding="utf-8")
    assert main(["--file", str(path)]) == 2
    assert "Input error" in capsys.readouterr().err


def test_file_with_empty_body_is_an_input_error(tmp_path, capsys):
    path = tmp_path / "empty.json"
    path.write_text(json.dumps({"sender": "a@b.com", "subject": "s", "body": "  "}),
                    encoding="utf-8")
    assert main(["--file", str(path)]) == 2
    assert "empty" in capsys.readouterr().err


# --- output format ------------------------------------------------------------

def test_json_option_prints_the_raw_result_as_valid_json(capsys):
    assert main(["--body", "text", "--json"], analyze=recording_analyze([])) == 0
    assert json.loads(capsys.readouterr().out) == RESULT


def test_default_output_is_the_readable_report_not_json(capsys):
    main(["--body", "text"], analyze=recording_analyze([]))
    out = capsys.readouterr().out
    assert out.startswith("Verdict: PHISHING")
    assert "Risk score: 92/100" in out


# --- exit codes and messages --------------------------------------------------

def test_success_exit_code_is_zero():
    assert main(["--body", "text"], analyze=recording_analyze([])) == 0


@pytest.mark.parametrize(
    "error, code, message",
    [
        (LLMError("timeout"), 3, "timeout"),
        (LLMConfigError("OPENAI_API_KEY is not set"), 3, "OPENAI_API_KEY"),
        (OutputError("not valid JSON"), 4, "not valid JSON"),
    ],
)
def test_errors_map_to_exit_codes_and_messages(capsys, error, code, message):
    assert main(["--body", "text"], analyze=raising(error)) == code
    captured = capsys.readouterr()
    assert message in captured.err
    assert captured.out == ""        # errors go to stderr, nothing on stdout


def test_error_exit_codes_are_distinct():
    codes = {
        main(["--body", " "]),
        main(["--body", "x"], analyze=raising(LLMError("e"))),
        main(["--body", "x"], analyze=raising(OutputError("e"))),
    }
    assert codes == {2, 3, 4}