"""Replay the test cases of the JavaScript library."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from n2words import Form, available_languages, get_language

FIXTURES = Path(__file__).parent / "fixtures"
FORMS: tuple[Form, ...] = ("cardinal", "ordinal", "currency")


@pytest.mark.parametrize("form", FORMS)
@pytest.mark.parametrize("tag", available_languages())
def test_conversions(tag: str, form: Form) -> None:
    language = get_language(tag)
    path = FIXTURES / f"{tag}.json"
    given: dict[str, Any] = {}
    if not path.exists():
        # A bare tag replays the cases of its locale, naming the currency they assume.
        path = FIXTURES / f"{language.locale}.json"
        if form == "currency":
            given["currency"] = get_language(language.locale).default_currency
    cases = json.loads(path.read_text("utf-8"))[form]
    convert = getattr(language, f"to_{form}")

    actual = [
        (value, convert(value, **{**given, **options}), options) for value, _, options in cases
    ]

    assert actual == [tuple(case) for case in cases]


@pytest.mark.parametrize(
    ("tag", "words"),
    [
        ("hr-HR", "deset bilijarda jedan euro"),
        ("lt-LT", "dešimt kvadrilijonų vienas euras"),
        ("ru-RU", "десять квадриллионов один рубль"),
        ("sr-Latn-RS", "deset bilijarda jedan dinar"),
        ("uk-UA", "десять квадрильйонів одна гривня"),
    ],
)
def test_large_amounts_agree_with_their_last_digit(tag: str, words: str) -> None:
    """The one place where JavaScript is not followed: it rounds these to 10**16."""
    assert get_language(tag).to_currency(10**16 + 1) == words
