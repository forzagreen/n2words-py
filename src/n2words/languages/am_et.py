"""Amharic in the Ethiopic script, with decimals read digit by digit."""

from __future__ import annotations

from n2words._currencies import AM as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words.languages._amharic import Speller

SCALES = ["", *"ሺ ሚሊዮን ቢሊዮን".split()]

CARDINAL_LIMIT = ORDINAL_LIMIT = CURRENCY_LIMIT = 1000 ** len(SCALES)

AMHARIC = Speller(
    ones=["", *"አንድ ሁለት ሶስት አራት አምስት ስድስት ሰባት ስምንት ዘጠኝ".split()],
    ten="አስር",
    teen="አስራ",
    tens=["", "", *"ሃያ ሰላሳ አርባ ሃምሳ ስልሳ ሰባ ሰማንያ ዘጠና".split()],
    hundred="መቶ",
    scales=SCALES,
    zero="ዜሮ",
    minus="አሉታዊ",
    point="ነጥብ",
    first="አንደኛ",
    ordinal_suffix="ኛ",
)


@validate_options
def to_cardinal(value: Number, /) -> str:
    """Spell a number.

    >>> to_cardinal(2500)
    'ሁለት ሺ አምስት መቶ'
    """
    return AMHARIC.cardinal(parse_cardinal(value, CARDINAL_LIMIT))


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position.

    >>> to_ordinal(21)
    'ሃያ አንድኛ'
    """
    return AMHARIC.ordinal(parse_ordinal(value, ORDINAL_LIMIT))


@validate_options
def to_currency(value: Number, /, *, currency: str = "ETB") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(42.5)
    'አርባ ሁለት ብር ሃምሳ ሳንቲም'
    """
    return AMHARIC.money(parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT))
