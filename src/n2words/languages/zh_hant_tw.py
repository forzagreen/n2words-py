"""Traditional Chinese, in financial numerals unless asked otherwise: 12 is "壹拾貳"."""

from __future__ import annotations

from n2words._currencies import ZH_HANT as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words.languages import _chinese as chinese

SCRIPT = chinese.Script(
    formal=chinese.Numerals("零 壹 貳 參 肆 伍 陸 柒 捌 玖".split(), ("仟", "佰", "拾", "")),
    common=chinese.Numerals("零 一 二 三 四 五 六 七 八 九".split(), ("千", "百", "十", "")),
    wan="萬",
    yi="億",
    minus="負",
    point="點",
)

CARDINAL_LIMIT = ORDINAL_LIMIT = CURRENCY_LIMIT = chinese.LIMIT


@validate_options
def to_cardinal(value: Number, /, *, formal: bool = True) -> str:
    """Spell a number.

    Args:
        value: The number to spell.
        formal: Use the financial numerals, which are harder to forge.

    >>> to_cardinal(1005)
    '壹仟零伍'
    >>> to_cardinal(1005, formal=False)
    '一千零五'
    """
    number = parse_cardinal(value, CARDINAL_LIMIT)
    return chinese.cardinal(number, SCRIPT, formal)


@validate_options
def to_ordinal(value: Number, /, *, formal: bool = True) -> str:
    """Spell a position.

    Args:
        value: The position to spell.
        formal: Use the financial numerals, which are harder to forge.

    >>> to_ordinal(12, formal=False)
    '第一十二'
    """
    n = parse_ordinal(value, ORDINAL_LIMIT)
    return chinese.ORDINAL_PREFIX + chinese.integer(n, SCRIPT, formal)


@validate_options
def to_currency(value: Number, /, *, formal: bool = True, currency: str = "TWD") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        formal: Use the financial numerals and the financial name of the unit.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(42.05)
    '肆拾貳圓零伍分'
    >>> to_currency(42.5, formal=False)
    '四十二元五角整'
    """
    amount = parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT)
    return chinese.money(amount, SCRIPT, formal)
