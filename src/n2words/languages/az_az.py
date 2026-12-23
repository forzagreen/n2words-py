"""Azerbaijani: a close relative of Turkish, so 1100 is "min yüz" with no word for "one"."""

from __future__ import annotations

from n2words._currencies import AZ as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words.languages._turkic import Turkic

AZERBAIJANI = Turkic(
    ones=["", *"bir iki üç dörd beş altı yeddi səkkiz doqquz".split()],
    tens=["", *"on iyirmi otuz qırx əlli altmış yetmiş səksən doxsan".split()],
    hundred="yüz",
    scales=["", *"min milyon milyar trilyon katrilyon kentilyon".split()],
    zero="sıfır",
    minus="mənfi",
    point="nöqtə",
)

CARDINAL_LIMIT = ORDINAL_LIMIT = CURRENCY_LIMIT = 1000 ** len(AZERBAIJANI.scales)


@validate_options
def to_cardinal(value: Number, /) -> str:
    """Spell a number.

    >>> to_cardinal(1121)
    'min yüz iyirmi bir'
    """
    number = parse_cardinal(value, CARDINAL_LIMIT, fraction_limit=CARDINAL_LIMIT)
    return AZERBAIJANI.cardinal(number)


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position, written as a single word.

    >>> to_ordinal(4), to_ordinal(1021)
    ('dördüncü', 'miniyirmibirinci')
    """
    return AZERBAIJANI.ordinal(parse_ordinal(value, ORDINAL_LIMIT))


@validate_options
def to_currency(value: Number, /, *, currency: str = "AZN") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(1.5)
    'bir manat əlli qəpik'
    """
    return AZERBAIJANI.money(parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT))
