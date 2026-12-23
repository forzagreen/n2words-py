"""Vietnamese: "lẻ" fills a missing hundred, and 1 and 5 change their sound after tens.

105 is "một trăm lẻ năm", 25 is "hai mươi lăm".
"""

from __future__ import annotations

from n2words._currencies import VI as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words._spelling import fraction_words, split_groups

ONES = "không một hai ba bốn năm sáu bảy tám chín".split()
# SCALES[i] names 1000 ** i.
SCALES = ["", "nghìn", "triệu", "tỷ", "nghìn tỷ", "triệu tỷ", "tỷ tỷ"]
ZERO = ONES[0]
MINUS = "âm"
POINT = "phẩy"

CARDINAL_LIMIT = ORDINAL_LIMIT = CURRENCY_LIMIT = 1000 ** len(SCALES)


def _below_hundred(n: int) -> str:
    tens, ones = divmod(n, 10)
    if not tens:
        return ONES[ones]
    words = ["mười"] if tens == 1 else [ONES[tens], "mươi"]
    if ones == 5:
        words.append("lăm")
    elif ones == 1 and tens > 1:
        words.append("mốt")
    elif ones:
        words.append(ONES[ones])
    return " ".join(words)


def _below_thousand(n: int) -> str:
    hundreds, rest = divmod(n, 100)
    if not hundreds:
        return _below_hundred(rest)
    words = [ONES[hundreds], "trăm"]
    if rest:
        if rest < 10:
            words.append("lẻ")
        words.append(_below_hundred(rest))
    return " ".join(words)


def _integer(n: int) -> str:
    words: list[str] = []
    for power, group in reversed(list(enumerate(split_groups(n)))):
        if not group:
            continue
        # "lẻ" also marks the hundreds missing from a last group that follows others.
        # n2words says it before tens too (1021), and never in the middle groups.
        if words and not power and group < 100:
            words.append("lẻ")
        words.append(_below_thousand(group))
        if power:
            words.append(SCALES[power])
    return " ".join(words) or ZERO


@validate_options
def to_cardinal(value: Number, /) -> str:
    """Spell a number.

    >>> to_cardinal(1_000_005)
    'một triệu lẻ năm'
    >>> to_cardinal(121.05)
    'một trăm hai mươi mốt phẩy không năm'
    """
    number = parse_cardinal(value, CARDINAL_LIMIT, fraction_limit=CARDINAL_LIMIT)
    words = [MINUS] if number.negative else []
    words.append(_integer(number.integer))
    if number.fraction:
        words += [POINT, *fraction_words(number.fraction, ZERO, _integer)]
    return " ".join(words)


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position.

    >>> to_ordinal(1), to_ordinal(25)
    ('thứ nhất', 'thứ hai mươi lăm')
    """
    n = parse_ordinal(value, ORDINAL_LIMIT)
    return f"thứ {'nhất' if n == 1 else _integer(n)}"


@validate_options
def to_currency(value: Number, /, *, currency: str = "VND") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(1_500_000)
    'một triệu năm trăm nghìn đồng'
    """
    amount = parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT)
    words = [MINUS] if amount.negative else []
    # No currency here has a subunit, so parse_money leaves only whole units.
    words += [_integer(amount.units), amount.currency.major[0]]
    return " ".join(words)
