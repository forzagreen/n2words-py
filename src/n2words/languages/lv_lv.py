"""Latvian: a single thousand is not counted, and 101 is "simtu viens"."""

from __future__ import annotations

from collections.abc import Sequence
from functools import partial

from n2words._currencies import LV as CURRENCIES
from n2words._options import Gender, validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words.languages import _slavic as slavic

_MASCULINE = [
    "",
    *"""
    viens divi trīs četri pieci seši septiņi astoņi deviņi
    desmit vienpadsmit divpadsmit trīspadsmit četrpadsmit
    piecpadsmit sešpadsmit septiņpadsmit astoņpadsmit deviņpadsmit
    """.split(),
]
_UNITS: dict[Gender, list[str]] = {
    "masculine": _MASCULINE,
    "feminine": [
        "",
        *"viena divas trīs četras piecas sešas septiņas astoņas deviņas".split(),
        *_MASCULINE[10:],
    ],
}
_TENS = """
    _ _ divdesmit trīsdesmit četrdesmit piecdesmit
    sešdesmit septiņdesmit astoņdesmit deviņdesmit
""".split()
_HUNDREDS = ["", "simts", *(f"{one} simti" for one in _MASCULINE[2:10])]
_ZERO = "nulle"
_MINUS = "mīnus"
_POINT = "komats"
# _SCALES[i] holds the singular and plural of the name of 1000 ** i.
_SCALES = [
    scale.split()
    for scale in (
        "",
        "tūkstotis tūkstoši",
        "miljons miljoni",
        "miljards miljardi",
        "triljons triljoni",
        "kvadriljons kvadriljoni",
        "kvintiljons kvintiljoni",
        "sikstiljons sikstiljoni",
        "septiljons septiljoni",
        "oktiljons oktiljoni",
    )
]

_ORDINAL_UNITS = """
    _ pirmais otrais trešais ceturtais piektais sestais septītais astotais devītais
    desmitais vienpadsmitais divpadsmitais trīspadsmitais četrpadsmitais
    piecpadsmitais sešpadsmitais septiņpadsmitais astoņpadsmitais deviņpadsmitais
""".split()
_ORDINAL_TENS = """
    _ _ divdesmitais trīsdesmitais četrdesmitais piecdesmitais
    sešdesmitais septiņdesmitais astoņdesmitais deviņdesmitais
""".split()
_ORDINAL_HUNDREDS = """
    _ simtais divsimtais trīssimtais četrsimtais piecsimtais
    sešsimtais septiņsimtais astoņsimtais deviņsimtais
""".split()
_ORDINAL_SCALES = ["", *"tūkstošais miljonais miljardais triljonais".split()]

CARDINAL_LIMIT = CURRENCY_LIMIT = 1000 ** len(_SCALES)
ORDINAL_LIMIT = 1000 ** len(_ORDINAL_SCALES)


def _below_thousand(n: int, gender: Gender = "masculine") -> str:
    words = slavic.below_thousand(n, _UNITS[gender], _TENS, _HUNDREDS)
    # A hundred goes into the genitive before a bare unit.
    if 100 < n < 110:
        return f"simtu{words.removeprefix('simts')}"
    return words


def _is_singular(n: int) -> bool:
    return n % 10 == 1 and n % 100 != 11


def _group(power: int, group: int) -> str:
    if not power:
        return _below_thousand(group)
    singular, plural = _SCALES[power]
    scale = singular if _is_singular(group) else plural
    return scale if group == 1 else f"{_below_thousand(group)} {scale}"


def _integer(n: int, gender: Gender) -> str:
    if not n:
        return _ZERO
    # n2words honours the gender only when there is nothing above the hundreds.
    if n < 1000:
        return _below_thousand(n, gender)
    return slavic.join_groups(n, _group)


def _noun(n: int, forms: Sequence[str]) -> str:
    # "eiro" never changes; "cents" has a genitive for round numbers and the teens.
    if len(forms) == 1:
        return forms[0]
    if n % 10 == 0 or 10 <= n % 100 <= 19:
        return forms[2]
    return forms[0] if _is_singular(n) else forms[1]


def _ordinal_group(power: int, group: int) -> str:
    if not power:
        return slavic.ordinal_below_thousand(
            group,
            units=_ORDINAL_UNITS,
            tens=_TENS,
            round_tens=_ORDINAL_TENS,
            hundreds=_HUNDREDS,
            round_hundreds=_ORDINAL_HUNDREDS,
        )
    if group == 1:
        return _ORDINAL_SCALES[power]
    return f"{_group(power, group)} {_ORDINAL_SCALES[power]}"


@validate_options
def to_cardinal(value: Number, /, *, gender: Gender = "masculine") -> str:
    """Spell a number.

    Args:
        value: The number to spell.
        gender: The gender of the noun being counted, which changes most units
            in numbers below a thousand.

    >>> to_cardinal(1101)
    'tūkstotis simtu viens'
    >>> to_cardinal(22, gender="feminine")
    'divdesmit divas'
    """
    number = parse_cardinal(value, CARDINAL_LIMIT, fraction_limit=CARDINAL_LIMIT)
    spell = partial(_integer, gender=gender)
    return slavic.cardinal(number, spell, minus=_MINUS, separator=_POINT, zero=_ZERO)


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position, in the masculine.

    >>> to_ordinal(2000)
    'divi tūkstoši tūkstošais'
    """
    n = parse_ordinal(value, ORDINAL_LIMIT)
    # n2words names the scale twice for round numbers, as above.
    return slavic.join_ordinal_groups(n, _group, _ordinal_group)


@validate_options
def to_currency(value: Number, /, *, currency: str = "EUR") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(2.21)
    'divi eiro divdesmit viens cents'
    """
    amount = parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT)
    return slavic.money(amount, _integer, _noun, minus=_MINUS)
