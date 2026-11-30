"""Tests for the cybershield CLI."""

import io
import sys

import pytest

from cybershield.cli import main

FULL_SAMPLE = "Abcd1234!xyz"
WEAK_SAMPLE = "abc"


@pytest.fixture(autouse=True)
def password_from_stdin(monkeypatch):
    """Feed test passwords through stdin, as the CLI now requires.

    A positional argument would put the secret in argv, where every local
    process can read it via /proc/<pid>/cmdline and where it lands in shell
    history. Tests must use the same safe path as real users.
    """

    def feed(value: str) -> None:
        monkeypatch.setattr(sys, "stdin", io.StringIO(f"{value}\n"))

    feed(FULL_SAMPLE)
    return feed


def test_reports_score_and_label(capsys):
    rc = main([])
    capture = capsys.readouterr()
    assert rc == 0
    assert "score: 100/100 (Strong)" in capture.out


def test_prints_suggestions_for_weak_password(password_from_stdin, capsys):
    password_from_stdin(WEAK_SAMPLE)
    rc = main([])
    capture = capsys.readouterr()
    assert rc == 0
    assert "score: 15/100 (Weak)" in capture.out
    assert "  - Add uppercase letters." in capture.out
    assert "  - Add numbers." in capture.out


def test_require_score_failing_exits_one(password_from_stdin, capsys):
    password_from_stdin(WEAK_SAMPLE)
    rc = main(["--require-score", "80"])
    capsys.readouterr()
    assert rc == 1


def test_require_score_met_exits_zero(capsys):
    rc = main(["--require-score", "80"])
    capsys.readouterr()
    assert rc == 0


def test_password_is_not_accepted_as_an_argument(capsys):
    with pytest.raises(SystemExit) as exc:
        main([FULL_SAMPLE])
    assert exc.value.code == 2
    assert "unrecognized arguments" in capsys.readouterr().err


def test_stdin_flag_reads_from_stdin(capsys):
    rc = main(["--stdin"])
    capture = capsys.readouterr()
    assert rc == 0
    assert "score: 100/100 (Strong)" in capture.out


def test_require_score_out_of_range():
    with pytest.raises(SystemExit) as exc:
        main(["--require-score", "150"])
    assert exc.value.code == 2


def test_common_password_scores_weak_and_gate_fails(password_from_stdin, capsys):
    password_from_stdin("Password1")
    rc = main(["--require-score", "50"])
    capture = capsys.readouterr()
    assert rc == 1
    assert "(Weak)" in capture.out
    assert "commonly used password" in capture.out
