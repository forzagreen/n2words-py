"""Ukrainian: like Russian, but with few ordinals past the billions, "мільярдний"."""

from __future__ import annotations

from functools import partial

from n2words._currencies import UK as CURRENCIES
from n2words._options import Gender, validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words.languages import _slavic as slavic

_MASCULINE = [
    "",
    *"""
    один два три чотири п'ять шість сім вісім дев'ять
    десять одинадцять дванадцять тринадцять чотирнадцять
    п'ятнадцять шістнадцять сімнадцять вісімнадцять дев'ятнадцять
    """.split(),
]
_UNITS: dict[Gender, list[str]] = {
    "masculine": _MASCULINE,
    "feminine": ["", "одна", "дві", *_MASCULINE[3:]],
}
_TENS = [
    "",
    "",
    *"двадцять тридцять сорок п'ятдесят шістдесят сімдесят вісімдесят дев'яносто".split(),
]
_HUNDREDS = [
    "",
    *"сто двісті триста чотириста п'ятсот шістсот сімсот вісімсот дев'ятсот".split(),
]
_ZERO = "нуль"
_MINUS = "мінус"
_POINT = "кома"
# _SCALES[i] holds the singular, few and many forms of the name of 1000 ** i.
_SCALES = [
    scale.split()
    for scale in (
        "",
        "тисяча тисячі тисяч",
        "мільйон мільйони мільйонів",
        "мільярд мільярди мільярдів",
        "трильйон трильйони трильйонів",
        "квадрильйон квадрильйони квадрильйонів",
        "квінтильйон квінтильйони квінтильйонів",
        "секстильйон секстильйони секстильйонів",
        "септильйон септильйони септильйонів",
        "октильйон октильйони октильйонів",
    )
]

_ORDINAL_UNITS = """
    _ перший другий третій четвертий п'ятий шостий сьомий восьмий дев'ятий
    десятий одинадцятий дванадцятий тринадцятий чотирнадцятий
    п'ятнадцятий шістнадцятий сімнадцятий вісімнадцятий дев'ятнадцятий
""".split()
_ORDINAL_TENS = """
    _ _ двадцятий тридцятий сороковий п'ятдесятий
    шістдесятий сімдесятий вісімдесятий дев'яностий
""".split()
_ORDINAL_HUNDREDS = """
    _ сотий двохсотий трьохсотий чотирьохсотий п'ятисотий
    шестисотий семисотий восьмисотий дев'ятисотий
""".split()
_ORDINAL_SCALES = ["", *"тисячний мільйонний мільярдний трильйонний".split()]
# The count of an ordinal scale is part of the same word: "двадцятиоднотисячний".
_PREFIX_UNITS = [
    "",
    *"""
    одно двох трьох чотирьох п'яти шести семи восьми дев'яти
    десяти одинадцяти дванадцяти тринадцяти чотирнадцяти
    п'ятнадцяти шістнадцяти сімнадцяти вісімнадцяти дев'ятнадцяти
    """.split(),
]
_PREFIX_TENS = [
    "",
    "",
    *"""
    двадцяти тридцяти сорока п'ятдесяти шістдесяти сімдесяти вісімдесяти дев'яносто
    """.split(),
]
_PREFIX_HUNDREDS = [
    "",
    *"""
    сто двохсот трьохсот чотирьохсот п'ятсот шістсот сімсот вісімсот дев'ятсот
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
    'дві тисячі два'
    >>> to_cardinal(1.01, gender="feminine")
    'одна кома нуль одна'
    """
    number = parse_cardinal(value, CARDINAL_LIMIT, fraction_limit=CARDINAL_LIMIT)
    spell = partial(_integer, gender=gender)
    return slavic.cardinal(number, spell, minus=_MINUS, separator=_POINT, zero=_ZERO)


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position, in the masculine.

    >>> to_ordinal(2000), to_ordinal(2023)
    ('двохтисячний', 'дві тисячі двадцять третій')
    """
    n = parse_ordinal(value, ORDINAL_LIMIT)
    return slavic.join_ordinal_groups(n, _group, _ordinal_group)


@validate_options
def to_currency(value: Number, /, *, currency: str = "UAH") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(21.02)
    'двадцять одна гривня дві копійки'
    """
    amount = parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT)
    return slavic.money(amount, _integer, slavic.plural_by_last_digit, minus=_MINUS)
