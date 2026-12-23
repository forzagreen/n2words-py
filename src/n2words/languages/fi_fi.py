"""Finnish: no "one" before a hundred or a thousand, and decimals read digit by digit.

121 is "sata kaksikymmentäyksi", 1.25 is "yksi pilkku kaksi viisi".
"""

from __future__ import annotations

from n2words._currencies import FI as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words._spelling import plural, split_groups

_ONES = ["", *"yksi kaksi kolme neljä viisi kuusi seitsemän kahdeksan yhdeksän".split()]
_TEENS = """
    kymmenen yksitoista kaksitoista kolmetoista neljätoista
    viisitoista kuusitoista seitsemäntoista kahdeksantoista yhdeksäntoista
""".split()
_TENS = [
    "",
    "",
    *"""
    kaksikymmentä kolmekymmentä neljäkymmentä viisikymmentä kuusikymmentä
    seitsemänkymmentä kahdeksankymmentä yhdeksänkymmentä
    """.split(),
]
# _SCALES[i] names 1000 ** i.
_SCALES = ["", *"tuhat miljoona miljardi biljoona triljoona".split()]
_ORDINAL_ONES = [
    "",
    *"ensimmäinen toinen kolmas neljäs viides kuudes seitsemäs kahdeksas yhdeksäs".split(),
]
_ORDINAL_TEENS = """
    kymmenes yhdestoista kahdestoista kolmastoista neljästoista
    viidestoista kuudestoista seitsemästoista kahdeksastoista yhdeksästoista
""".split()
_ORDINAL_TENS = [
    "",
    "",
    *"""
    kahdeskymmenes kolmaskymmenes neljäskymmenes viideskymmenes kuudeskymmenes
    seitsemäskymmenes kahdeksaskymmenes yhdeksäskymmenes
    """.split(),
]
_ZERO = "nolla"
_MINUS = "miinus"
_POINT = "pilkku"

CARDINAL_LIMIT = ORDINAL_LIMIT = CURRENCY_LIMIT = 1000 ** len(_SCALES)


def _below_hundred(n: int) -> str:
    """Spell 0 to 99, where 0 is silent."""
    tens, ones = divmod(n, 10)
    if tens == 1:
        return _TEENS[ones]
    return _TENS[tens] + _ONES[ones]


def _below_thousand(n: int) -> str:
    hundreds, rest = divmod(n, 100)
    head = ""
    if hundreds:
        head = "sata" if hundreds == 1 else f"{_ONES[hundreds]} sata"
    return " ".join(filter(None, (head, _below_hundred(rest))))


def _integer(n: int) -> str:
    words: list[str] = []
    for power, group in reversed(list(enumerate(split_groups(n)))):
        if not group:
            continue
        # "tuhat", but "yksi miljoona".
        if not (power == 1 and group == 1):
            words.append(_below_thousand(group))
        if power:
            words.append(_SCALES[power])
    return " ".join(words) or _ZERO


def _ordinal(n: int) -> str:
    # n2words only adds "s" to the cardinal from a hundred up.
    if n >= 100:
        return f"{_integer(n)}s"
    if n < 10:
        return _ORDINAL_ONES[n]
    tens, ones = divmod(n, 10)
    if tens == 1:
        return _ORDINAL_TEENS[ones]
    if ones == 0:
        return _ORDINAL_TENS[tens]
    return _TENS[tens] + _ORDINAL_ONES[ones]


@validate_options
def to_cardinal(value: Number, /) -> str:
    """Spell a number.

    >>> to_cardinal(1_001_100)
    'yksi miljoona tuhat sata'
    >>> to_cardinal("3.05")
    'kolme pilkku nolla viisi'
    """
    negative, integer, fraction = parse_cardinal(value, CARDINAL_LIMIT)
    words = [_MINUS] if negative else []
    words.append(_integer(integer))
    if fraction:
        words.append(_POINT)
        words += [_ONES[int(digit)] or _ZERO for digit in fraction]
    return " ".join(words)


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position.

    >>> to_ordinal(2), to_ordinal(21)
    ('toinen', 'kaksikymmentäensimmäinen')
    """
    return _ordinal(parse_ordinal(value, ORDINAL_LIMIT))


@validate_options
def to_currency(value: Number, /, *, currency: str = "EUR") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(2.01)
    'kaksi euroa yksi sentti'
    """
    amount = parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT)
    words = [_MINUS] if amount.negative else []
    for count, noun, _ in amount.parts():
        words += [_integer(count), plural(count, noun)]
    return " ".join(words)
