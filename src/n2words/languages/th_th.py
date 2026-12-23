"""Thai: written without spaces, and counted in millions: "ล้านล้าน" is a million million."""

from __future__ import annotations

from n2words._currencies import TH as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words._spelling import split_groups

ONES = ["", *"หนึ่ง สอง สาม สี่ ห้า หก เจ็ด แปด เก้า".split()]
# The places below a million, from the hundred thousands down to the hundreds.
PLACES = ((100_000, "แสน"), (10_000, "หมื่น"), (1000, "พัน"), (100, "ร้อย"))
TEN = "สิบ"
# Twenty and a final one have words of their own.
TWENTY = "ยี่สิบ"
FINAL_ONE = "เอ็ด"
MILLION = "ล้าน"
ZERO = "ศูนย์"
MINUS = "ลบ"
POINT = "จุด"
ORDINAL_PREFIX = "ที่"
# Closes an amount of whole baht: "exactly".
EXACTLY = "ถ้วน"

CARDINAL_LIMIT = ORDINAL_LIMIT = CURRENCY_LIMIT = None


def _below_million(n: int) -> str:
    words = []
    rest = n
    for size, name in PLACES:
        digit, rest = divmod(rest, size)
        if digit:
            words.append(ONES[digit] + name)
    tens, ones = divmod(rest, 10)
    if tens == 2:
        words.append(TWENTY)
    elif tens:
        words.append(TEN if tens == 1 else ONES[tens] + TEN)
    if ones:
        words.append(FINAL_ONE if ones == 1 and n > 1 else ONES[ones])
    return "".join(words)


def _integer(n: int) -> str:
    groups = split_groups(n, 1_000_000)
    words = [
        _below_million(group) + MILLION * power
        for power, group in reversed(list(enumerate(groups)))
        if group
    ]
    return "".join(words) or ZERO


@validate_options
def to_cardinal(value: Number, /) -> str:
    """Spell a number.

    >>> to_cardinal(121)
    'หนึ่งร้อยยี่สิบเอ็ด'
    """
    negative, integer, fraction = parse_cardinal(value, CARDINAL_LIMIT)
    words = [MINUS] if negative else []
    words.append(_integer(integer))
    if fraction:
        words.append(POINT)
        words += [ONES[int(digit)] or ZERO for digit in fraction]
    return "".join(words)


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position.

    >>> to_ordinal(21)
    'ที่ยี่สิบเอ็ด'
    """
    return ORDINAL_PREFIX + _integer(parse_ordinal(value, ORDINAL_LIMIT))


@validate_options
def to_currency(value: Number, /, *, currency: str = "THB") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(5)
    'ห้าบาทถ้วน'
    >>> to_currency(5.25)
    'ห้าบาทยี่สิบห้าสตางค์'
    """
    negative, units, subunits, names = parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT)
    words = [MINUS] if negative else []
    words += [_integer(units), names.major[0]]
    words += [_integer(subunits), names.minor[0]] if subunits else [EXACTLY]
    return "".join(words)
