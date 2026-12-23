"""German: units come before tens and everything below a million is one word.

21 is "einundzwanzig" ("one-and-twenty"), 2001000 is "zwei Millionen eintausend".
"""

from __future__ import annotations

from n2words._currencies import DE as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words._spelling import fraction_words, split_groups

_ONES = ["", *"eins zwei drei vier fünf sechs sieben acht neun".split()]
_TEENS = """
    zehn elf zwölf dreizehn vierzehn fünfzehn sechzehn siebzehn achtzehn neunzehn
""".split()
_TENS = ["", "", *"zwanzig dreißig vierzig fünfzig sechzig siebzig achtzig neunzig".split()]
# _SCALES[i] names 1000 ** i.
_SCALES = [
    "",
    *"""
    tausend Million Milliarde Billion Billiarde Trillion Trilliarde Quadrillion Quadrilliarde
    """.split(),
]
# The ordinals below twenty; from there on the cardinal takes "ste".
_ORDINALS = """
    nullte erste zweite dritte vierte fünfte sechste siebte achte neunte
    zehnte elfte zwölfte dreizehnte vierzehnte fünfzehnte sechzehnte siebzehnte achtzehnte neunzehnte
""".split()
_ZERO = "null"
_MINUS = "minus"
_POINT = "komma"

CARDINAL_LIMIT = ORDINAL_LIMIT = CURRENCY_LIMIT = 1000 ** len(_SCALES)


def _below_hundred(n: int) -> str:
    """Spell 0 to 99, where 0 is silent."""
    tens, ones = divmod(n, 10)
    if tens == 0:
        return _ONES[ones]
    if tens == 1:
        return _TEENS[ones]
    if ones == 0:
        return _TENS[tens]
    return f"{'ein' if ones == 1 else _ONES[ones]}und{_TENS[tens]}"


def _hundreds(n: int) -> str:
    """Spell the hundreds of 0 to 999."""
    count = n // 100
    if not count:
        return ""
    return f"{'ein' if count == 1 else _ONES[count]}hundert"


def _below_thousand(n: int) -> str:
    return _hundreds(n) + _below_hundred(n % 100)


def _counting(n: int) -> str:
    """Spell 1 to 999 in front of a word: a final "eins" loses its "s"."""
    words = _below_thousand(n)
    return words[:-1] if n % 100 == 1 else words


def _millions(n: int) -> list[str]:
    """Spell everything from the millions up, each scale noun a word of its own."""
    words: list[str] = []
    for power, group in reversed(list(enumerate(split_groups(n)))):
        if power < 2 or not group:
            continue
        scale = _SCALES[power]
        if group == 1:
            words += ["eine", scale]
        else:
            plural = f"{scale}n" if scale.endswith("e") else f"{scale}en"
            words += [_below_thousand(group), plural]
    return words


def _thousands(n: int) -> str:
    """Spell the thousands of a number, "" if it has none."""
    count = n // 1000 % 1000
    return f"{_counting(count)}tausend" if count else ""


def _integer(n: int) -> str:
    words = _millions(n)
    if tail := _thousands(n) + _below_thousand(n % 1000):
        words.append(tail)
    return " ".join(words) or _ZERO


def _ordinal(n: int) -> str:
    """Spell a position. Only the last word changes."""
    if n % 1_000_000:
        words = _millions(n)
        units = n % 1000
        if not units:
            ending = "ste"
        elif 0 < units % 100 < 20:
            ending = _hundreds(units) + _ORDINALS[units % 100]
        else:
            ending = f"{_below_thousand(units)}ste"
        words.append(_thousands(n) + ending)
    else:
        # A scale noun in last place is written as one lowercase word with its
        # count: "zweimillionste". "ein" is dropped only if nothing precedes it.
        power, group = next((i, group) for i, group in enumerate(split_groups(n)) if group)
        words = _millions(n - group * 1000**power)
        count = "" if n == 1000**power else _counting(group)
        words.append(f"{count}{_SCALES[power].lower().removesuffix('e')}ste")
    return " ".join(words)


def _count(n: int) -> str:
    """Spell a number of things: "ein Euro", "einhundertein Euro"."""
    words = _integer(n)
    return words[:-1] if n % 100 == 1 else words


@validate_options
def to_cardinal(value: Number, /) -> str:
    """Spell a number.

    >>> to_cardinal(1_000_021)
    'eine Million einundzwanzig'
    """
    negative, integer, fraction = parse_cardinal(
        value, CARDINAL_LIMIT, fraction_limit=CARDINAL_LIMIT
    )
    words = [_MINUS] if negative else []
    words.append(_integer(integer))
    if fraction:
        words += [_POINT, *fraction_words(fraction, _ZERO, _integer)]
    return " ".join(words)


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position.

    >>> to_ordinal(107), to_ordinal(2_000_000)
    ('einhundertsiebte', 'zweimillionste')
    """
    return _ordinal(parse_ordinal(value, ORDINAL_LIMIT))


@validate_options
def to_currency(value: Number, /, *, and_: bool = True, currency: str = "EUR") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        and_: Say "und" between the units and the subunits.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(101.01)
    'einhundertein Euro und ein Cent'
    """
    amount = parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT)
    words = (" und " if and_ else " ").join(
        f"{_count(count)} {noun[0]}" for count, noun, _ in amount.parts()
    )
    return f"{_MINUS} {words}" if amount.negative else words
