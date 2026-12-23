"""Japanese in kanji, counted in myriads: 12345 is "一万二千三百四十五"."""

from __future__ import annotations

from collections.abc import Sequence

from n2words._currencies import JA as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words._spelling import split_groups

DIGITS = "零 一 二 三 四 五 六 七 八 九".split()
PLACES = ("千", "百", "十", "")
# SCALES[i] names 10_000 ** i.
SCALES = [
    "",
    *"万 億 兆 京 垓 秭 穣 溝 澗 正 載 極 恒河沙 阿僧祇 那由他 不可思議 無量大数".split(),
]
MINUS = "マイナス"
POINT = "点"
ORDINAL_PREFIX = "第"

CARDINAL_LIMIT = ORDINAL_LIMIT = CURRENCY_LIMIT = 10_000 ** len(SCALES)


def below_myriad(n: int, digits: Sequence[str], places: Sequence[str]) -> str:
    """Spell 1 to 9999, not saying "one" before ten, a hundred or a thousand.

    Korean counts the same way, with its own words.
    """
    words = []
    for power, place in zip((1000, 100, 10, 1), places, strict=True):
        digit = n // power % 10
        if digit == 1 and place:
            words.append(place)
        elif digit:
            words.append(digits[digit] + place)
    return "".join(words)


def _integer(n: int) -> str:
    # Unlike a ten or a thousand, 万 and above do take their "一": 一万.
    groups = reversed(list(enumerate(split_groups(n, 10_000))))
    words = [below_myriad(group, DIGITS, PLACES) + SCALES[i] for i, group in groups if group]
    return "".join(words) or DIGITS[0]


@validate_options
def to_cardinal(value: Number, /) -> str:
    """Spell a number, reading the decimals digit by digit.

    >>> to_cardinal(11_111)
    '一万千百十一'
    >>> to_cardinal("-3.05")
    'マイナス三点零五'
    """
    number = parse_cardinal(value, CARDINAL_LIMIT)
    words = [MINUS if number.negative else "", _integer(number.integer)]
    if number.fraction:
        words += [POINT, *(DIGITS[int(digit)] for digit in number.fraction)]
    return "".join(words)


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position.

    >>> to_ordinal(100)
    '第百'
    """
    return ORDINAL_PREFIX + _integer(parse_ordinal(value, ORDINAL_LIMIT))


@validate_options
def to_currency(value: Number, /, *, currency: str = "JPY") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(10_000)
    '一万円'
    """
    negative, units, _, names = parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT)
    return f"{MINUS if negative else ''}{_integer(units)}{names.major[0]}"
