"""American English: "one hundred twenty-three", without "and" unless asked for."""

from __future__ import annotations

from functools import partial

from n2words._currencies import EN as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words.languages import _english as english

CARDINAL_LIMIT = ORDINAL_LIMIT = CURRENCY_LIMIT = 1000 ** len(english.SCALES)


@validate_options
def to_cardinal(value: Number, /, *, hundred_pairing: bool = False, and_: bool = False) -> str:
    """Spell a number.

    Args:
        value: The number to spell.
        hundred_pairing: Count 1100 to 9999 in hundreds: "fifteen hundred".
        and_: Say "and" after hundreds: "one hundred and one".

    >>> to_cardinal(1501)
    'one thousand five hundred one'
    >>> to_cardinal(1501, hundred_pairing=True, and_=True)
    'fifteen hundred and one'
    """
    number = parse_cardinal(value, CARDINAL_LIMIT, fraction_limit=CARDINAL_LIMIT)
    spell = partial(english.integer, and_=and_)
    if hundred_pairing:
        return english.cardinal(number, partial(english.integer_in_hundreds, and_=and_), spell)
    return english.cardinal(number, spell)


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position.

    >>> to_ordinal(1042)
    'one thousand forty-second'
    """
    return english.ordinal(english.integer(parse_ordinal(value, ORDINAL_LIMIT), and_=False))


@validate_options
def to_currency(value: Number, /, *, and_: bool = True, currency: str = "USD") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        and_: Say "and" between the units and the subunits.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(42.5)
    'forty-two dollars and fifty cents'
    >>> to_currency(42.5, and_=False, currency="GBP")
    'forty-two pounds fifty pence'
    """
    amount = parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT)
    return english.money(amount, partial(english.integer, and_=False), and_)
