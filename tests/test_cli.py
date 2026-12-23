"""The n2words command."""

from __future__ import annotations

import io
import json
import subprocess
import sys
from typing import NamedTuple, Protocol

import pytest

from n2words import available_languages
from n2words.cli import main


class Result(NamedTuple):
    status: int
    out: str
    err: str


class Run(Protocol):
    def __call__(self, *arguments: str, stdin: str = "") -> Result: ...


@pytest.fixture
def run(capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch) -> Run:
    def run(*arguments: str, stdin: str = "") -> Result:
        monkeypatch.setattr("sys.stdin", io.StringIO(stdin))
        try:
            status = main(arguments)
        except SystemExit as exit_:
            status = int(exit_.code or 0)
        return Result(status, *capsys.readouterr())

    return run


@pytest.mark.parametrize(
    ("arguments", "words"),
    [
        ("42", "forty-two"),
        ("-42", "minus forty-two"),
        ("-1.5 --lang en-GB", "minus one point five"),
        ("42 -l fr --ordinal", "quarante-deuxième"),
        ("42 -l fr --form ordinal", "quarante-deuxième"),
        ("42.50 --lang en-US --form currency", "forty-two dollars and fifty cents"),
        ("42.50 --currency eur", "forty-two euro and fifty cents"),
        ("1.5 -l en-US --currency USD --no-and", "one dollar fifty cents"),
        ("101 -l es --gender feminine", "ciento una"),
        ("1500 --hundred-pairing", "fifteen hundred"),
        ("1500 -l nl --no-hundred-pairing", "duizend vijfhonderd"),
        ("1 2", "one\ntwo"),
    ],
)
def test_converts(run: Run, arguments: str, words: str) -> None:
    assert run(*arguments.split()) == (0, f"{words}\n", "")


def test_reads_standard_input(run: Run) -> None:
    assert run("--ordinal", stdin="1\n\n 2 \n") == (0, "first\n\nsecond\n", "")
    assert run("-", stdin="3") == (0, "three\n", "")


def test_goes_on_after_a_refusal(run: Run) -> None:
    status, out, err = run("1", "abc", "1e99", "2")

    assert status == 1
    assert out == "one\ntwo\n"
    assert err.splitlines() == [
        "n2words: abc: not a number: 'abc'",
        "n2words: 1e99: number too large: the largest supported value is 10**66 - 1",
    ]


def test_json(run: Run) -> None:
    status, out, err = run("1", "abc", "-l", "ru", "--json")

    first, second = map(json.loads, out.splitlines())
    assert (status, err) == (1, "")
    assert first == {
        "input": "1",
        "lang": "ru",
        "form": "cardinal",
        "options": {"gender": "masculine"},
        "words": "один",
    }
    assert second["error"] == {"type": "ValueError", "message": "not a number: 'abc'"}


@pytest.mark.parametrize(
    ("arguments", "message"),
    [
        ("1 --lang xx", "unknown language: 'xx'"),
        ("1 --lang pt", "try pt-BR, pt-PT"),
        ("1 --gender feminine", "unrecognized arguments: --gender"),
        ("1 -l es --gender neuter", "invalid choice: 'neuter'"),
        ("1 --form currency", "en names a language, not a country"),
        ("1 --currency XXX", "en has no words for XXX"),
        ("1 --ordinal --currency EUR", "not allowed with"),
    ],
)
def test_wrong_usage(run: Run, arguments: str, message: str) -> None:
    status, out, err = run(*arguments.split())

    assert (status, out) == (2, "")
    assert message in err


def test_help_describes_the_language(run: Run) -> None:
    status, out, _ = run("--help", "--lang", "es-MX")

    assert status == 0
    assert "Mexican Spanish (es-MX), cardinal numbers up to 10**30 - 1" in out
    assert "--gender {masculine,feminine}" in out


@pytest.mark.parametrize("form", ["cardinal", "ordinal", "currency"])
@pytest.mark.parametrize("tag", available_languages())
def test_every_language_has_help(run: Run, tag: str, form: str) -> None:
    status, out, _ = run("--help", "--lang", tag, "--form", form)

    assert status == 0
    assert f"({tag}), {form} numbers" in out


def test_list(run: Run) -> None:
    _, out, _ = run("--list")
    assert [line.split()[0] for line in out.splitlines()] == list(available_languages())

    _, out, _ = run("--list", "--json")
    english = next(entry for entry in json.loads(out) if entry["lang"] == "en")
    assert english["locale"] == "en-US"
    assert english["forms"]["cardinal"]["largest"] == "10**66 - 1"
    assert english["forms"]["currency"]["options"]["currency"]["default"] is None


def test_runs_as_a_module() -> None:
    command = [sys.executable, "-m", "n2words", "7"]
    result = subprocess.run(command, capture_output=True, text=True, check=True)
    assert result.stdout == "seven\n"


def test_closed_pipe_is_not_an_error() -> None:
    script = f"yes 5 | {sys.executable} -m n2words | head -n 1"
    result = subprocess.run(["bash", "-c", script], capture_output=True, text=True, check=True)
    assert (result.stdout, result.stderr) == ("five\n", "")
