"""Finnish: one word below a million, "kaksituhattakolmesataa", and "kaksi miljoonaa" above.

In an ordinal every part is ordinal: 2003rd is "kahdestuhanneskolmas".
"""

from __future__ import annotations

from n2words._currencies import FI as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words._spelling import plural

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
# The singular, and the partitive that follows any other count, of the scale words that
# stand on their own. 10**15 has none: it is "tuhat biljoonaa".
_SCALES = [
    (10**12, ("biljoona", "biljoonaa")),
    (10**9, ("miljardi", "miljardia")),
    (10**6, ("miljoona", "miljoonaa")),
]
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

CARDINAL_LIMIT = ORDINAL_LIMIT = CURRENCY_LIMIT = 10**18


def _below_hundred(n: int) -> str:
    """Spell 0 to 99, where 0 is silent."""
    tens, ones = divmod(n, 10)
    if tens == 1:
        return _TEENS[ones]
    return _TENS[tens] + _ONES[ones]


def _below_million(n: int) -> str:
    """Spell 0 to 999,999 as one word, where 0 is silent."""
    thousands, rest = divmod(n, 1000)
    hundreds, rest = divmod(rest, 100)
    words = ""
    if thousands:
        words += "tuhat" if thousands == 1 else f"{_below_million(thousands)}tuhatta"
    if hundreds:
        words += "sata" if hundreds == 1 else f"{_ONES[hundreds]}sataa"
    return words + _below_hundred(rest)


def _integer(n: int) -> str:
    words: list[str] = []
    for scale, noun in _SCALES:
        count, n = divmod(n, scale)
        if count:
            words += [_below_million(count), plural(count, noun)]
    if n:
        words.append(_below_million(n))
    return " ".join(words) or _ZERO


def _ordinal_count(n: int) -> str:
    """Spell the count of a hundred or more, where second is "kahdes" and not "toinen"."""
    return "kahdes" if n == 2 else _ordinal_below_million(n)


def _ordinal_below_million(n: int) -> str:
    thousands, rest = divmod(n, 1000)
    hundreds, rest = divmod(rest, 100)
    tens, ones = divmod(rest, 10)
    words = ""
    if thousands:
        words += f"{_ordinal_count(thousands) if thousands > 1 else ''}tuhannes"
    if hundreds:
        words += f"{_ordinal_count(hundreds) if hundreds > 1 else ''}sadas"
    return words + (
        _ORDINAL_TEENS[ones] if tens == 1 else _ORDINAL_TENS[tens] + _ORDINAL_ONES[ones]
    )


def _ordinal(n: int) -> str:
    words: list[str] = []
    for scale, (noun, _) in _SCALES:
        count, n = divmod(n, scale)
        if count > 1:
            words.append(_ordinal_count(count))
        if count:
            words.append(f"{noun}s")
    if n:
        words.append(_ordinal_below_million(n))
    return " ".join(words)


@validate_options
def to_cardinal(value: Number, /) -> str:
    """Spell a number.

    >>> to_cardinal(1_001_100)
    'yksi miljoona tuhatsata'
    >>> to_cardinal(2_200)
    'kaksituhattakaksisataa'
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
    ('toinen', 'kahdeskymmenesensimmäinen')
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
