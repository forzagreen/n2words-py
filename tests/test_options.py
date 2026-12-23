"""Options are declared in signatures, and checked against them."""

from __future__ import annotations

from typing import Any

import pytest

from n2words import available_languages, get_language, to_cardinal, to_currency, to_ordinal
from n2words._registry import FORMS, Form


@pytest.mark.parametrize("convert", [to_cardinal, to_ordinal, to_currency])
def test_unknown_option(convert: Any) -> None:
    with pytest.raises(TypeError, match="unknown option 'color'"):
        convert(1, "en-US", color="red")


def test_unknown_option_lists_the_known_ones() -> None:
    with pytest.raises(TypeError, match="expected: hundred_pairing, and_"):
        to_cardinal(1, "en", gender="feminine")
    with pytest.raises(TypeError, match="expected: no options"):
        to_cardinal(1, "en-GB", and_=True)


@pytest.mark.parametrize("value", ["yes", 1, None])
def test_flags_must_be_bool(value: Any) -> None:
    with pytest.raises(TypeError, match="and_ must be a bool"):
        to_cardinal(1, "en", and_=value)


def test_choices_must_be_known() -> None:
    with pytest.raises(ValueError, match="gender must be one of: masculine, feminine"):
        to_cardinal(1, "es", gender="femenine")
    with pytest.raises(TypeError, match="gender must be a str"):
        to_cardinal(1, "es", gender=1)  # type: ignore[arg-type]


def test_currency_must_be_known() -> None:
    with pytest.raises(ValueError, match="currency must be one of: EUR, MXN, USD"):
        to_currency(1, "es", currency="JPY")
    with pytest.raises(TypeError, match="currency must be a str"):
        to_currency(1, "es-ES", currency=None)  # type: ignore[arg-type]


@pytest.mark.parametrize("form", FORMS)
@pytest.mark.parametrize("tag", available_languages())
def test_declarations(tag: str, form: Form) -> None:
    """Every declared option works, is described, and does nothing at its default."""
    language = get_language(tag)
    convert = getattr(language, f"to_{form}")
    options = language.options(form)
    currency = {"currency": language.currencies[0]} if form == "currency" else {}

    for name, option in options.items():
        assert option.description, f"{name} has no description"
        for choice in option.choices or ((False, True) if option.type is bool else ("X",)):
            assert convert(21, **{**currency, name: choice})
        if option.default is not None:
            plain = convert(1121, **currency) if name != "currency" else convert(1121)
            assert convert(1121, **{**currency, name: option.default}) == plain


def test_validation_applies_to_language_modules_too() -> None:
    from n2words.languages import es_es

    assert es_es.to_cardinal(1, gender="feminine") == "una"
    with pytest.raises(ValueError, match="gender must be one of"):
        es_es.to_cardinal(1, gender="femenine")  # type: ignore[arg-type]
