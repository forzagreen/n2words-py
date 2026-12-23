"""British English: "one hundred and twenty-three", "one million and one"."""

from __future__ import annotations

from functools import partial

from n2words._currencies import EN as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words._spelling import split_groups
from n2words.languages import _english as english

CARDINAL_LIMIT = ORDINAL_LIMIT = CURRENCY_LIMIT = 1000 ** len(english.SCALES)

_integer = partial(english.integer, and_=True)


@validate_options
def to_cardinal(value: Number, /) -> str:
    """Spell a number.

    >>> to_cardinal(1_000_101)
    'one million one hundred and one'
    """
    number = parse_cardinal(value, CARDINAL_LIMIT, fraction_limit=CARDINAL_LIMIT)
    return english.cardinal(number, _integer)


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position.

    >>> to_ordinal(1042)
    'one thousand and forty-second'
    """
    n = parse_ordinal(value, ORDINAL_LIMIT)
    words = _integer(n)
    # n2words says "one million and five thousandth", though the cardinal has no "and".
    power, group = next((i, group) for i, group in enumerate(split_groups(n)) if group)
    if power and group < 100 and n >= 1000 ** (power + 1):
        start, count, scale = words.rsplit(" ", 2)
        words = f"{start} and {count} {scale}"
    return english.ordinal(words)


@validate_options
def to_currency(value: Number, /, *, and_: bool = True, currency: str = "GBP") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        and_: Say "and" between the units and the subunits.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(101.01)
    'one hundred and one pounds and one penny'
    """
    amount = parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT)
    return english.money(amount, _integer, and_)
