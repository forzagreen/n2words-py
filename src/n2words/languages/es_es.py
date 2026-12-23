"""Spanish of Spain: long scale, so 10**9 is "mil millones" and "billón" is 10**12."""

from __future__ import annotations

from n2words._currencies import ES as CURRENCIES
from n2words._options import Gender, validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words.languages import _spanish as spanish

_SCALE = spanish.Scale(
    1_000_000,
    [
        ("millón", "millones"),
        ("billón", "billones"),
        ("trillón", "trillones"),
        ("cuatrillón", "cuatrillones"),
    ],
)

CARDINAL_LIMIT = CURRENCY_LIMIT = _SCALE.limit
# Ordinals stop where the count of millions would need more than one fused word.
ORDINAL_LIMIT = 1000**3


@validate_options
def to_cardinal(value: Number, /, *, gender: Gender = "masculine") -> str:
    """Spell a number.

    Args:
        value: The number to spell.
        gender: The gender of what is being counted: "veintiuno" or "veintiuna".

    >>> to_cardinal(1_000_000_000)
    'mil millones'
    >>> to_cardinal(221, gender="feminine")
    'doscientas veintiuna'
    """
    number = parse_cardinal(value, CARDINAL_LIMIT, fraction_limit=CARDINAL_LIMIT)
    return spanish.cardinal(number, _SCALE, gender)


@validate_options
def to_ordinal(value: Number, /, *, gender: Gender = "masculine") -> str:
    """Spell a position.

    Args:
        value: The position to spell.
        gender: The gender of what is being ranked: "primero" or "primera".

    >>> to_ordinal(2021)
    'dosmilésimo vigesimoprimero'
    """
    return spanish.ordinal(parse_ordinal(value, ORDINAL_LIMIT), gender)


@validate_options
def to_currency(value: Number, /, *, and_: bool = True, currency: str = "EUR") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        and_: Say "con" between the units and the subunits.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(21.5)
    'veintiún euros con cincuenta céntimos'
    """
    amount = parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT)
    return spanish.money(amount, _SCALE, and_)
