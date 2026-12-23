"""Amharic in the Latin script, with decimals read digit by digit."""

from __future__ import annotations

from n2words._currencies import AM_LATN as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words.languages._amharic import Speller

SCALES = ["", *"shi miliyon billiyon".split()]

CARDINAL_LIMIT = ORDINAL_LIMIT = CURRENCY_LIMIT = 1000 ** len(SCALES)

AMHARIC = Speller(
    ones=["", *"and hulet sost arat amist siddist sebat siment zeteny".split()],
    ten="asir",
    teen="asra",
    tens=["", "", *"haya selasa arba hamsa silsa seba semanya zetena".split()],
    hundred="meto",
    scales=SCALES,
    zero="zero",
    minus="asitegna",
    point="netib",
    first="andenya",
    ordinal_suffix="nya",
)


@validate_options
def to_cardinal(value: Number, /) -> str:
    """Spell a number.

    >>> to_cardinal(2500)
    'hulet shi amist meto'
    """
    return AMHARIC.cardinal(parse_cardinal(value, CARDINAL_LIMIT))


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position.

    >>> to_ordinal(21)
    'haya andnya'
    """
    return AMHARIC.ordinal(parse_ordinal(value, ORDINAL_LIMIT))


@validate_options
def to_currency(value: Number, /, *, currency: str = "ETB") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(42.5)
    'arba hulet birr hamsa santim'
    """
    return AMHARIC.money(parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT))
