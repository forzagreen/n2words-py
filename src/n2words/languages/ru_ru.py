"""Russian: thousands are feminine, "две тысячи", and millions are not, "два миллиона"."""

from __future__ import annotations

from functools import partial

from n2words._currencies import RU as CURRENCIES
from n2words._options import Gender, validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words.languages import _slavic as slavic

_MASCULINE = [
    "",
    *"""
    один два три четыре пять шесть семь восемь девять
    десять одиннадцать двенадцать тринадцать четырнадцать
    пятнадцать шестнадцать семнадцать восемнадцать девятнадцать
    """.split(),
]
_UNITS: dict[Gender, list[str]] = {
    "masculine": _MASCULINE,
    "feminine": ["", "одна", "две", *_MASCULINE[3:]],
}
_TENS = [
    "",
    "",
    *"двадцать тридцать сорок пятьдесят шестьдесят семьдесят восемьдесят девяносто".split(),
]
_HUNDREDS = [
    "",
    *"сто двести триста четыреста пятьсот шестьсот семьсот восемьсот девятьсот".split(),
]
_ZERO = "ноль"
_MINUS = "минус"
_POINT = "запятая"
# _SCALES[i] holds the singular, few and many forms of the name of 1000 ** i.
_SCALES = [
    scale.split()
    for scale in (
        "",
        "тысяча тысячи тысяч",
        "миллион миллиона миллионов",
        "миллиард миллиарда миллиардов",
        "триллион триллиона триллионов",
        "квадриллион квадриллиона квадриллионов",
        "квинтиллион квинтиллиона квинтиллионов",
        "секстиллион секстиллиона секстиллионов",
        "септиллион септиллиона септиллионов",
        "октиллион октиллиона октиллионов",
        "нониллион нониллиона нониллионов",
    )
]

_ORDINAL_UNITS = """
    _ первый второй третий четвёртый пятый шестой седьмой восьмой девятый
    десятый одиннадцатый двенадцатый тринадцатый четырнадцатый
    пятнадцатый шестнадцатый семнадцатый восемнадцатый девятнадцатый
""".split()
_ORDINAL_TENS = """
    _ _ двадцатый тридцатый сороковой пятидесятый
    шестидесятый семидесятый восьмидесятый девяностый
""".split()
_ORDINAL_HUNDREDS = """
    _ сотый двухсотый трёхсотый четырёхсотый пятисотый
    шестисотый семисотый восьмисотый девятисотый
""".split()
_ORDINAL_SCALES = [
    "",
    *"""
    тысячный миллионный миллиардный триллионный квадриллионный
    квинтиллионный секстиллионный септиллионный октиллионный нониллионный
    """.split(),
]
# The count of an ordinal scale is part of the same word: "двадцатиоднотысячный".
_PREFIX_UNITS = [
    "",
    *"""
    одно двух трёх четырёх пяти шести семи восьми девяти
    десяти одиннадцати двенадцати тринадцати четырнадцати
    пятнадцати шестнадцати семнадцати восемнадцати девятнадцати
    """.split(),
]
_PREFIX_TENS = [
    "",
    "",
    *"""
    двадцати тридцати сорока пятидесяти шестидесяти семидесяти восьмидесяти девяносто
    """.split(),
]
_PREFIX_HUNDREDS = [
    "",
    *"""
    сто двухсот трёхсот четырёхсот пятисот шестисот семисот восьмисот девятисот
    """.split(),
]

CARDINAL_LIMIT = CURRENCY_LIMIT = 1000 ** len(_SCALES)
ORDINAL_LIMIT = 1000 ** len(_ORDINAL_SCALES)


def _below_thousand(n: int, gender: Gender) -> str:
    return slavic.below_thousand(n, _UNITS[gender], _TENS, _HUNDREDS)


def _group(power: int, group: int, gender: Gender = "masculine") -> str:
    """Spell a group and its scale; gender is that of whatever the units count."""
    if not power:
        return _below_thousand(group, gender)
    words = _below_thousand(group, "feminine" if power == 1 else "masculine")
    return f"{words} {slavic.plural_by_last_digit(group, _SCALES[power])}"


def _integer(n: int, gender: Gender) -> str:
    return slavic.join_groups(n, partial(_group, gender=gender)) if n else _ZERO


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
    count = slavic.below_thousand(group, _PREFIX_UNITS, _PREFIX_TENS, _PREFIX_HUNDREDS)
    return count.replace(" ", "") + _ORDINAL_SCALES[power]


@validate_options
def to_cardinal(value: Number, /, *, gender: Gender = "masculine") -> str:
    """Spell a number.

    Args:
        value: The number to spell.
        gender: The gender of the noun being counted, which changes one and two.

    >>> to_cardinal(2002)
    'две тысячи два'
    >>> to_cardinal(1.01, gender="feminine")
    'одна запятая ноль одна'
    """
    number = parse_cardinal(value, CARDINAL_LIMIT, fraction_limit=CARDINAL_LIMIT)
    spell = partial(_integer, gender=gender)
    return slavic.cardinal(number, spell, minus=_MINUS, separator=_POINT, zero=_ZERO)


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position, in the masculine.

    >>> to_ordinal(2000), to_ordinal(2023)
    ('двухтысячный', 'две тысячи двадцать третий')
    """
    n = parse_ordinal(value, ORDINAL_LIMIT)
    return slavic.join_ordinal_groups(n, _group, _ordinal_group)


@validate_options
def to_currency(value: Number, /, *, and_: bool = True, currency: str = "RUB") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        and_: Say "и" between the units and the subunits.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(21.02)
    'двадцать один рубль и две копейки'
    """
    amount = parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT)
    return slavic.money(
        amount,
        _integer,
        slavic.plural_by_last_digit,
        minus=_MINUS,
        conjunction="и" if and_ else "",
    )
