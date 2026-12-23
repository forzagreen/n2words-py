"""Biblical Hebrew, masculine unless asked otherwise: 23 is "עשרים ושלשה"."""

from __future__ import annotations

from functools import partial

from n2words._currencies import HBO as CURRENCIES
from n2words._options import Gender, validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words.languages import _hebrew as hebrew

CARDINAL_LIMIT = hebrew.CARDINAL_LIMIT
ORDINAL_LIMIT = hebrew.ORDINAL_LIMIT
CURRENCY_LIMIT = hebrew.CURRENCY_LIMIT

# n2words says just "מאה" (100th) for every round hundred: 200th, 300th and so on.
_ROUND_HUNDREDS = ["", *["מאה"] * 9]


@validate_options
def to_cardinal(
    value: Number, /, *, gender: Gender = "masculine", and_word: str = hebrew.AND
) -> str:
    """Spell a number.

    Args:
        value: The number to spell.
        gender: The gender of what is being counted.
        and_word: The conjunction, prefixed to the word it joins.

    >>> to_cardinal(3000)
    'שלשה אלפים'
    >>> to_cardinal(3000, gender="feminine")
    'שלשת אלפים'
    """
    number = parse_cardinal(value, CARDINAL_LIMIT)
    forms = hebrew.FEMININE if gender == "feminine" else hebrew.MASCULINE
    return hebrew.cardinal(number, forms, and_word)


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position.

    >>> to_ordinal(1003)
    'אלף שלישי'
    """
    n = parse_ordinal(value, ORDINAL_LIMIT)
    return hebrew.ordinal(n, hebrew.MASCULINE, round_hundreds=_ROUND_HUNDREDS)


@validate_options
def to_currency(value: Number, /, *, currency: str = "ILS") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(3.03)
    'שלשה שקלים שלש גרות'
    """
    amount = parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT)
    return hebrew.money(amount, partial(hebrew.integer, forms=hebrew.MASCULINE))
