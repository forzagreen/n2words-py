"""Lithuanian: every hundred and scale is counted, "vienas šimtas vienas tūkstantis"."""

from __future__ import annotations

from collections.abc import Sequence
from functools import partial

from n2words._currencies import LT as CURRENCIES
from n2words._options import Gender, validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words.languages import _slavic as slavic

_MASCULINE = [
    "",
    *"""
    vienas du trys keturi penki šeši septyni aštuoni devyni
    dešimt vienuolika dvylika trylika keturiolika
    penkiolika šešiolika septyniolika aštuoniolika devyniolika
    """.split(),
]
_UNITS: dict[Gender, list[str]] = {
    "masculine": _MASCULINE,
    "feminine": [
        "",
        *"viena dvi trys keturios penkios šešios septynios aštuonios devynios".split(),
        *_MASCULINE[10:],
    ],
}
_TENS = """
    _ _ dvidešimt trisdešimt keturiasdešimt penkiasdešimt
    šešiasdešimt septyniasdešimt aštuoniasdešimt devyniasdešimt
""".split()
_HUNDREDS = ["", "vienas šimtas", *(f"{one} šimtai" for one in _MASCULINE[2:10])]
_ZERO = "nulis"
_MINUS = "minus"
_POINT = "kablelis"
# _SCALES[i] holds the forms of the name of 1000 ** i that follow 1, 2 and 10.
_SCALES = [
    scale.split()
    for scale in (
        "",
        "tūkstantis tūkstančiai tūkstančių",
        "milijonas milijonai milijonų",
        "milijardas milijardai milijardų",
        "trilijonas trilijonai trilijonų",
        "kvadrilijonas kvadrilijonai kvadrilijonų",
        "kvintilijonas kvintilijonai kvintilijonų",
        "sikstilijonas sikstilijonai sikstilijonų",
        "septilijonas septilijonai septilijonų",
        "oktilijonas oktilijonai oktilijonų",
    )
]

_ORDINAL_UNITS = """
    _ pirmas antras trečias ketvirtas penktas šeštas septintas aštuntas devintas
    dešimtas vienuoliktas dvyliktas tryliktas keturioliktas
    penkioliktas šešioliktas septynioliktas aštuonioliktas devynioliktas
""".split()
_ORDINAL_TENS = """
    _ _ dvidešimtas trisdešimtas keturiasdešimtas penkiasdešimtas
    šešiasdešimtas septyniasdešimtas aštuoniasdešimtas devyniasdešimtas
""".split()
_ORDINAL_HUNDREDS = [
    "",
    "šimtasis",
    *(
        f"{count} šimtasis"
        for count in "dviejų trijų keturių penkių šešių septynių aštuonių devynių".split()
    ),
]
_ORDINAL_SCALES = ["", *"tūkstantasis milijonasis milijardasis trilijonasis".split()]

CARDINAL_LIMIT = CURRENCY_LIMIT = 1000 ** len(_SCALES)
ORDINAL_LIMIT = 1000 ** len(_ORDINAL_SCALES)


def _below_thousand(n: int, gender: Gender = "masculine") -> str:
    return slavic.below_thousand(n, _UNITS[gender], _TENS, _HUNDREDS)


def _plural(n: int, forms: Sequence[str]) -> str:
    # Round numbers and the teens take the genitive plural.
    if n % 10 == 0 or 10 <= n % 100 <= 19:
        return forms[2]
    return forms[0] if n % 10 == 1 else forms[1]


def _group(power: int, group: int) -> str:
    if not power:
        return _below_thousand(group)
    return f"{_below_thousand(group)} {_plural(group, _SCALES[power])}"


def _integer(n: int, gender: Gender) -> str:
    if not n:
        return _ZERO
    # n2words honours the gender only when there is nothing above the hundreds.
    if n < 1000:
        return _below_thousand(n, gender)
    return slavic.join_groups(n, _group)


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

    >>> to_cardinal(11_121)
    'vienuolika tūkstančių vienas šimtas dvidešimt vienas'
    >>> to_cardinal(24, gender="feminine")
    'dvidešimt keturios'
    """
    number = parse_cardinal(value, CARDINAL_LIMIT, fraction_limit=CARDINAL_LIMIT)
    spell = partial(_integer, gender=gender)
    return slavic.cardinal(number, spell, minus=_MINUS, separator=_POINT, zero=_ZERO)


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position, in the masculine.

    >>> to_ordinal(2000)
    'du tūkstančiai tūkstantasis'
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

    >>> to_currency(21.1)
    'dvidešimt vienas euras dešimt centų'
    """
    amount = parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT)
    return slavic.money(amount, _integer, _plural, minus=_MINUS)
