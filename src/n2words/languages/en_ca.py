"""Canadian English: American numbers, but with "and" by default."""

from __future__ import annotations

from n2words._currencies import EN as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number
from n2words.languages import en_us
from n2words.languages.en_us import CARDINAL_LIMIT, CURRENCY_LIMIT, ORDINAL_LIMIT, to_ordinal

__all__ = [
    "CARDINAL_LIMIT",
    "CURRENCIES",
    "CURRENCY_LIMIT",
    "ORDINAL_LIMIT",
    "to_cardinal",
    "to_currency",
    "to_ordinal",
]


@validate_options
def to_cardinal(value: Number, /, *, hundred_pairing: bool = False, and_: bool = True) -> str:
    """Spell a number.

    Args:
        value: The number to spell.
        hundred_pairing: Count 1100 to 9999 in hundreds: "fifteen hundred".
        and_: Say "and" after hundreds: "one hundred and one".

    >>> to_cardinal(101), to_cardinal(101, and_=False)
    ('one hundred and one', 'one hundred one')
    """
    return en_us.to_cardinal(value, hundred_pairing=hundred_pairing, and_=and_)


@validate_options
def to_currency(value: Number, /, *, and_: bool = True, currency: str = "CAD") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        and_: Say "and" between the units and the subunits.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(42.5)
    'forty-two dollars and fifty cents'
    """
    return en_us.to_currency(value, and_=and_, currency=currency)
