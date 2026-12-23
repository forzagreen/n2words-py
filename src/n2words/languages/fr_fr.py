"""French of France: counts in twenties from seventy on, as in "quatre-vingt-dix"."""

from __future__ import annotations

from n2words._currencies import FR as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words.languages import _french as french

_BELOW_HUNDRED = [
    *french.UP_TO_69,
    "soixante-dix",
    "soixante et onze",
    *(f"soixante-{unit}" for unit in french.UNITS[12:]),
    *french.EIGHTIES,
    *(f"quatre-vingt-{unit}" for unit in french.UNITS[10:]),
]

CARDINAL_LIMIT = ORDINAL_LIMIT = CURRENCY_LIMIT = 1000 ** len(french.SCALES)


@validate_options
def to_cardinal(
    value: Number, /, *, with_hyphen_separator: bool = False, hundred_pairing: bool = False
) -> str:
    """Spell a number.

    Args:
        value: The number to spell.
        with_hyphen_separator: Join every word with a hyphen.
        hundred_pairing: Count 1100 to 1999 in hundreds: "dix-neuf cents".

    >>> to_cardinal(71)
    'soixante et onze'
    >>> to_cardinal(1900, hundred_pairing=True)
    'dix-neuf cents'
    """
    number = parse_cardinal(value, CARDINAL_LIMIT, fraction_limit=CARDINAL_LIMIT)
    return french.cardinal(
        number,
        _BELOW_HUNDRED,
        hyphenate=with_hyphen_separator,
        hundred_pairing=hundred_pairing,
    )


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position.

    >>> to_ordinal(80)
    'quatre-vingtième'
    """
    return french.ordinal(parse_ordinal(value, ORDINAL_LIMIT), _BELOW_HUNDRED)


@validate_options
def to_currency(value: Number, /, *, and_: bool = True, currency: str = "EUR") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        and_: Say "et" between the units and the subunits.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(1_000_000)
    "un million d'euros"
    >>> to_currency(80.01)
    'quatre-vingts euros et un centime'
    """
    amount = parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT)
    return french.money(amount, _BELOW_HUNDRED, and_)
