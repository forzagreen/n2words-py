"""How each kind of input is read, seen through English."""

from __future__ import annotations

import math
from decimal import Decimal
from fractions import Fraction
from typing import Any

import pytest

from n2words import to_cardinal, to_currency, to_ordinal


class Whole:
    """An integer type from another library, such as numpy.int64."""

    def __init__(self, value: int) -> None:
        self.value = value

    def __index__(self) -> int:
        return self.value


class LoudFloat(float):
    """A float with a repr of its own, such as numpy.float64."""

    def __repr__(self) -> str:
        return f"LoudFloat({super().__repr__()})"


@pytest.mark.parametrize(
    ("value", "words"),
    [
        (0, "zero"),
        (-7, "minus seven"),
        (10**21, "one sextillion"),
        (Whole(7), "seven"),
        (5.0, "five"),
        (-0.0, "zero"),
        (0.1, "zero point one"),
        (1e21, "one sextillion"),
        (1e23, "one hundred sextillion"),
        (1e-7, "zero point zero zero zero zero zero zero one"),
        (LoudFloat(2.5), "two point five"),
        (Decimal("5.0"), "five point zero"),
        (Decimal("1.50"), "one point fifty"),
        (Decimal("1E+3"), "one thousand"),
        ("42", "forty-two"),
        ("  42\n", "forty-two"),
        ("+42", "forty-two"),
        ("1_000", "one thousand"),
        ("007", "seven"),
        ("-0.5", "minus zero point five"),
        ("-0", "minus zero"),
        (".5", "zero point five"),
        ("5.", "five"),
        ("1.50", "one point fifty"),
        ("1.5e3", "one thousand five hundred"),
        ("1.5E-2", "zero point zero fifteen"),
        ("0.00", "zero point zero zero"),
        ("٤٢", "forty-two"),
    ],
)
def test_reads_number(value: Any, words: str) -> None:
    assert to_cardinal(value) == words


def test_floats_read_alike_in_every_form() -> None:
    # JavaScript spells the 23 digits of the binary value in the ordinal only.
    assert to_ordinal(1e23) == "one hundred sextillionth"
    assert to_currency(1e23, "en-US") == "one hundred sextillion dollars"


def test_text_and_decimals_are_exact() -> None:
    digits = "123456789012345678901234567890.12345678901234567890"

    assert to_cardinal(digits) == to_cardinal(Decimal(digits))
    assert to_cardinal(digits).startswith("one hundred twenty-three octillion")
    assert to_cardinal(digits).endswith("eight hundred ninety")


@pytest.mark.parametrize("value", [True, False, None, [1], b"1", 1j, Fraction(1, 3), object()])
@pytest.mark.parametrize("convert", [to_cardinal, to_ordinal, to_currency])
def test_rejects_other_types(convert: Any, value: Any) -> None:
    with pytest.raises(TypeError, match="expected an int, float, Decimal or str"):
        convert(value, "en-US")


@pytest.mark.parametrize(
    "value",
    [
        *("", " ", "abc", "1,000", "1.2.3", "0x10", "--1", "1e"),
        *("nan", "inf", "-Infinity", "sNaN", math.nan, math.inf, -math.inf),
        *(Decimal("NaN"), Decimal("Infinity")),
    ],
)
@pytest.mark.parametrize("convert", [to_cardinal, to_ordinal, to_currency])
def test_rejects_what_is_not_a_finite_number(convert: Any, value: Any) -> None:
    with pytest.raises(ValueError, match=r"not a number|must be finite"):
        convert(value, "en-US")


@pytest.mark.parametrize("value", ["1e999999999", "1e-999999999", Decimal("1e999999999")])
def test_rejects_huge_exponents_at_once(value: Any) -> None:
    with pytest.raises(OverflowError, match="more than 4300 digits"):
        to_cardinal(value, "th")


@pytest.mark.parametrize("value", [10**66, -(10**66), "1e66", "0." + "9" * 67])
def test_rejects_numbers_without_a_name(value: Any) -> None:
    with pytest.raises(OverflowError, match=r"largest supported value is 10\*\*66 - 1"):
        to_cardinal(value)


@pytest.mark.parametrize("value", [0, -1, -0.0, "-3"])
def test_ordinals_are_positive(value: Any) -> None:
    with pytest.raises(ValueError, match="must be positive"):
        to_ordinal(value)


@pytest.mark.parametrize("value", [1.5, "1.0", Decimal("2.50"), "1e-1"])
def test_ordinals_are_whole(value: Any) -> None:
    with pytest.raises(ValueError, match="must be whole"):
        to_ordinal(value)


@pytest.mark.parametrize("value", [3, 3.0, "3", Decimal(3), Whole(3)])
def test_ordinal_reads_every_type(value: Any) -> None:
    assert to_ordinal(value) == "third"


@pytest.mark.parametrize(
    ("value", "currency", "words"),
    [
        (0, "USD", "zero dollars"),
        (1, "USD", "one dollar"),
        (0.01, "USD", "one cent"),
        (1.5, "USD", "one dollar and fifty cents"),
        (-2.05, "USD", "minus two dollars and five cents"),
        # Dropped, not rounded
        ("1.999", "USD", "one dollar and ninety-nine cents"),
        (0.1 + 0.2, "USD", "thirty cents"),
        # A dinar is a thousand millimes
        ("1.5", "TND", "one dinar and five hundred millimes"),
        ("1.0015", "TND", "one dinar and one millime"),
        # One form for any number of rand
        (2, "ZAR", "two rand"),
    ],
)
def test_reads_money(value: Any, currency: str, words: str) -> None:
    assert to_currency(value, currency=currency) == words


def test_currency_without_subunit() -> None:
    assert to_currency(5, "ja-JP") == to_currency("5.00", "ja-JP")
    with pytest.raises(ValueError, match="JPY has no subunit"):
        to_currency(1.5, "ja-JP")
