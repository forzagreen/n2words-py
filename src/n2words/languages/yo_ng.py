"""Yoruba: counting in twenties, adding up to four and subtracting from five on.

21 is "ọ̀kan lé lógún" (one on twenty), 15 is "àrùndínlógún" (five short of twenty).
"""

from __future__ import annotations

from n2words._currencies import YO as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words._spelling import split_groups

ONES = ["", *"ọ̀kan èjì ẹ̀ta ẹ̀rin àrùn ẹ̀fà èje ẹ̀jọ ẹ̀sán ẹ̀wá".split()]
# 11 to 19: the first four add to ten, the rest subtract from twenty.
TEENS = """
    ọ̀kànlá èjìlá ẹ̀talá ẹ̀rinlá àrùndínlógún ẹ̀rìndínlógún ẹ̀tadínlógún èjìdínlógún ọ̀kàndínlógún
""".split()
# The tables of decades are indexed by the tens digit, up to a hundred.
DECADES = ["", "", *"ogún ọgbọ̀n ogójì àádọ́ta ogóta àádọ́rin ogórin àádọ́rùn ọgọ́rùn".split()]
# "on twenty", "on thirty"; with "dín" in front, "short of twenty".
ON_DECADES = [
    "",
    "",
    *"lógún lọgbọ̀n lógójì láàádọ́ta lógóta láàádọ́rin lógórin láàádọ́rùn lọ́gọ́rùn".split(),
]
# 200 and 400 have names of their own.
HUNDREDS = {1: "ọgọ́rùn", 2: "igba", 4: "irinwó"}
# So do ten and twenty thousand.
THOUSANDS = {1: "ẹgbẹ̀rún kan", 10: "ẹgbàárùn", 20: "ọ̀kẹ́"}
ZERO = "òdo"
MINUS = "àìní"
POINT = "àmì"
AND = "ó lé"

# Millions of millions are simply said as such, so there is no largest number.
CARDINAL_LIMIT = ORDINAL_LIMIT = CURRENCY_LIMIT = None


def _below_hundred(n: int) -> str:
    if n <= 10:
        return ONES[n]
    if n < 20:
        return TEENS[n - 11]
    tens, ones = divmod(n, 10)
    if not ones:
        return DECADES[tens]
    if ones <= 4:
        return f"{ONES[ones]} lé {ON_DECADES[tens]}"
    return f"{ONES[10 - ones]}dín{ON_DECADES[tens + 1]}"


def _below_thousand(n: int) -> str:
    hundreds, rest = divmod(n, 100)
    if not hundreds:
        return _below_hundred(rest)
    words = HUNDREDS.get(hundreds) or f"{ONES[hundreds]} {HUNDREDS[1]}"
    return f"{words} {AND} {_below_hundred(rest)}" if rest else words


def _below_million(n: int, *, follows: bool) -> list[str]:
    """Spell the thousands and the rest, as the parts that commas will separate.

    Args:
        n: A number below a million.
        follows: Whether millions come before, so that the rest is added with "ó lé".
    """
    thousands, rest = divmod(n, 1000)
    parts = []
    if thousands:
        parts.append(THOUSANDS.get(thousands) or f"ẹgbẹ̀rún {_below_thousand(thousands)}")
    if rest:
        words = _below_thousand(rest)
        parts.append(f"{AND} {words}" if follows or thousands else words)
    return parts


def _integer(n: int) -> str:
    if not n:
        return ZERO
    # The count of millions is itself a number, millions and all. Unrolled, each level
    # puts one more "mílíọ̀nù" in front and its own remainder at the end.
    *groups, top = split_groups(n, 1_000_000)
    millions = "mílíọ̀nù " * len(groups)
    # "one million" is "mílíọ̀nù kan".
    parts = ["kan"] if top == 1 and groups else _below_million(top, follows=False)
    for group in reversed(groups):
        parts += _below_million(group, follows=True)
    return millions + ", ".join(parts)


@validate_options
def to_cardinal(value: Number, /) -> str:
    """Spell a number.

    >>> to_cardinal(45)
    'àrùndínláàádọ́ta'
    >>> to_cardinal(1_000_021)
    'mílíọ̀nù kan, ó lé ọ̀kan lé lógún'
    """
    number = parse_cardinal(value, CARDINAL_LIMIT)
    words = [MINUS] if number.negative else []
    words.append(_integer(number.integer))
    if number.fraction:
        words += [POINT, *(ONES[int(digit)] or ZERO for digit in number.fraction)]
    return " ".join(words)


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position: "ìkẹ" and the number, with special words for first and second.

    >>> to_ordinal(1), to_ordinal(3)
    ('àkọ́kọ́', 'ìkẹẹ̀ta')
    """
    n = parse_ordinal(value, ORDINAL_LIMIT)
    if n <= 2:
        return "àkọ́kọ́" if n == 1 else "ìkejì"
    return f"ìkẹ{_integer(n)}"


@validate_options
def to_currency(value: Number, /, *, currency: str = "NGN") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(1.5)
    'ọ̀kan náírà àti àádọ́ta kọ́bọ̀'
    """
    amount = parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT)
    words = " àti ".join(f"{_integer(count)} {noun[0]}" for count, noun, _ in amount.parts())
    return f"{MINUS} {words}" if amount.negative else words
