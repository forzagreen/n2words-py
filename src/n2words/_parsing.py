"""Turn whatever the caller passed into the exact parts a language spells.

Everything a language needs to know about its input is decided here: which types
are numbers, how a float is read, and when a value is too large to have a name.
"""

from __future__ import annotations

from collections.abc import Mapping
from decimal import Decimal, InvalidOperation
from operator import index
from typing import NamedTuple, SupportsIndex, TypeAlias

from n2words._currencies import Currency, minor_digits
from n2words._options import Gender

Number: TypeAlias = SupportsIndex | float | Decimal | str
"""A value n2words can spell: any integer, a float, a Decimal, or numeric text."""

# CPython refuses to convert longer digit strings to int by default. Checking first
# keeps a short string such as "1e999999999" from expanding into gigabytes of zeros.
_MAX_DIGITS = 4300


class Cardinal(NamedTuple):
    """A number split at its decimal point."""

    negative: bool
    integer: int
    fraction: str
    """The digits after the point exactly as written, or "" if there are none."""


class Money(NamedTuple):
    """An amount of money split into whole units and subunits."""

    negative: bool
    units: int
    subunits: int
    currency: Currency

    def parts(self) -> list[tuple[int, tuple[str, ...], Gender]]:
        """List what has to be said: each count, with the forms and gender of its noun.

        Subunits are left out when there are none, and so are units when there are only
        subunits. Zero is still "zero euros".
        """
        parts = []
        if self.units or not self.subunits:
            parts.append((self.units, self.currency.major, self.currency.major_gender))
        if self.subunits:
            parts.append((self.subunits, self.currency.minor, self.currency.minor_gender))
        return parts


def parse_cardinal(
    value: Number, limit: int | None, *, fraction_limit: int | None = None
) -> Cardinal:
    """Parse any finite number.

    Args:
        value: The number to parse.
        limit: The first integer the language has no words for, or None.
        fraction_limit: The same for the fraction. Pass it when the language reads
            the fraction as a number ("point forty-two") rather than digit by digit.

    Raises:
        TypeError: If value is not a number.
        ValueError: If value is not finite or not numeric text.
        OverflowError: If value reaches a limit.
    """
    parsed = _split(value)
    check_limit(parsed.integer, limit)
    if fraction_limit is not None and parsed.fraction:
        check_limit(int(parsed.fraction), fraction_limit)
    return parsed


def parse_ordinal(value: Number, limit: int | None) -> int:
    """Parse a positive whole number, the only kind that has an ordinal.

    Raises:
        TypeError: If value is not a number.
        ValueError: If value is zero, negative, or has a decimal part.
        OverflowError: If value reaches the limit.
    """
    negative, integer, fraction = _split(value)
    if fraction:
        raise ValueError(f"ordinals must be whole numbers, got {value!r}")
    if negative or integer == 0:
        raise ValueError(f"ordinals must be positive, got {value!r}")
    check_limit(integer, limit)
    return integer


def parse_money(
    value: Number, currency: str, currencies: Mapping[str, Currency], limit: int | None
) -> Money:
    """Parse an amount in a currency the language has words for.

    Digits finer than the currency's subunit are dropped, not rounded, so that float
    noise such as ``0.1 + 0.2`` stays usable.

    Args:
        value: The amount to parse.
        currency: The ISO 4217 code of the amount.
        currencies: The currencies the language can name.
        limit: The first number of whole units the language has no words for, or None.

    Raises:
        TypeError: If value is not a number.
        ValueError: If value is not finite, the language cannot name the currency, or
            a currency without subunits is given a fractional amount.
        OverflowError: If value reaches the limit.
    """
    if currency not in currencies:
        raise ValueError(f"currency must be one of: {', '.join(currencies)}; got {currency!r}")
    negative, units, fraction = _split(value)
    check_limit(units, limit)
    digits = minor_digits(currency)
    # Two digits are kept even for a currency without subunits, so that 1.5 yen is
    # refused below instead of silently becoming 1 yen.
    subunits = int(fraction.ljust(3, "0")[: digits or 2])
    if subunits and not digits:
        raise ValueError(f"{currency} has no subunit, so {value!r} cannot be spelled")
    return Money(negative, units, subunits, currencies[currency])


def check_limit(number: int, limit: int | None) -> None:
    """Raise OverflowError if number is at or past the limit."""
    if limit is not None and number >= limit:
        raise OverflowError(
            f"number too large: the largest supported value is {describe_limit(limit)}"
        )


def describe_limit(limit: int) -> str:
    """Write the largest value below a limit, as a power of ten where it is one.

    >>> describe_limit(10**66)
    '10**66 - 1'
    """
    exponent = len(str(limit)) - 1
    return f"10**{exponent} - 1" if limit == 10**exponent else str(limit - 1)


def _split(value: Number) -> Cardinal:
    if isinstance(value, float):
        return _split_float(value)
    if isinstance(value, str):
        try:
            return _split_decimal(Decimal(value))
        except InvalidOperation:
            raise ValueError(f"not a number: {value!r}") from None
    if isinstance(value, Decimal):
        return _split_decimal(value)
    if isinstance(value, bool) or not hasattr(value, "__index__"):
        raise TypeError(f"expected an int, float, Decimal or str, got {type(value).__name__}")
    integer = index(value)
    return Cardinal(integer < 0, abs(integer), "")


def _split_float(value: float) -> Cardinal:
    # repr is the shortest text that reads back as the same float: 0.1 is "0.1", not
    # the 55 digits stored in memory. Called on float to see through subclasses.
    parsed = _split_decimal(Decimal(float.__repr__(value)))
    # 5.0 is just 5; only text and Decimals can ask for a trailing zero.
    if value.is_integer():
        return Cardinal(value < 0, parsed.integer, "")
    return parsed


def _split_decimal(value: Decimal) -> Cardinal:
    if not value.is_finite():
        raise ValueError(f"number must be finite, got {value}")
    exponent = value.as_tuple().exponent
    assert isinstance(exponent, int)  # it is only a letter for NaN and infinity
    if max(value.adjusted(), -exponent) >= _MAX_DIGITS:
        raise OverflowError(f"number too long: it has more than {_MAX_DIGITS} digits")
    integer, _, fraction = f"{value.copy_abs():f}".partition(".")
    return Cardinal(value.is_signed(), int(integer), fraction)
