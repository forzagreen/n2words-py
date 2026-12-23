"""Modern Hebrew, which counts in the feminine: 23 is "עשרים ושלש"."""

from __future__ import annotations

from n2words._currencies import HE as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words.languages import _hebrew as hebrew

CARDINAL_LIMIT = hebrew.CARDINAL_LIMIT
ORDINAL_LIMIT = hebrew.ORDINAL_LIMIT
CURRENCY_LIMIT = hebrew.CURRENCY_LIMIT

# Shekels are masculine, but n2words only changes the single digits.
_SHEKEL_FORMS = hebrew.FEMININE._replace(ones=hebrew.MASCULINE.ones)


# Ordinals are masculine too, apart from the thousands, which are only counted.
_ORDINAL_FORMS = _SHEKEL_FORMS._replace(teens=hebrew.MASCULINE.teens)


def _shekels(n: int) -> str:
    # From a thousand on, n2words falls back to the feminine throughout.
    return hebrew.integer(n, _SHEKEL_FORMS if n < 1000 else hebrew.FEMININE)


@validate_options
def to_cardinal(value: Number, /, *, and_word: str = hebrew.AND) -> str:
    """Spell a number.

    Args:
        value: The number to spell.
        and_word: The conjunction, prefixed to the word it joins.

    >>> to_cardinal(2023)
    'אלפיים עשרים ושלש'
    """
    number = parse_cardinal(value, CARDINAL_LIMIT)
    return hebrew.cardinal(number, hebrew.FEMININE, and_word)


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position, which past the tenth is the same as the number.

    >>> to_ordinal(3), to_ordinal(21)
    ('שלישי', 'עשרים ואחד')
    """
    n = parse_ordinal(value, ORDINAL_LIMIT)
    if n < len(hebrew.ORDINALS):
        return hebrew.ORDINALS[n]
    return hebrew.integer(n, hebrew.FEMININE, last_forms=_ORDINAL_FORMS)


@validate_options
def to_currency(value: Number, /, *, currency: str = "ILS") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(2.5)
    'שניים שקלים חמישים אגורות'
    """
    amount = parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT)
    return hebrew.money(amount, _shekels)
