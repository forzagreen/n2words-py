"""Hungarian: numbers are written as one word, hyphenated between thousands past 2000.

2001 is "kétezer-egy", and there is no largest number.
"""

from __future__ import annotations

from n2words._currencies import HU as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words._spelling import fraction_words, split_groups

_BELOW_THIRTY = """
    nulla egy kettő három négy öt hat hét nyolc kilenc
    tíz tizenegy tizenkettő tizenhárom tizennégy tizenöt tizenhat tizenhét tizennyolc tizenkilenc
    húsz huszonegy huszonkettő huszonhárom huszonnégy huszonöt huszonhat huszonhét huszonnyolc huszonkilenc
""".split()
_TENS = ["", "", "", *"harminc negyven ötven hatvan hetven nyolcvan kilencven".split()]
# _SCALES[i] names 1000 ** i.
_SCALES = [
    "",
    *"""
    ezer millió milliárd billió billiárd trillió trilliárd quadrillió quadrilliárd
    """.split(),
]
# Past the last scale, numbers are counted in it: "egyezerquadrilliárd".
_LARGEST_SCALE = 1000 ** (len(_SCALES) - 1)
_ORDINALS = {
    1: "első",
    2: "második",
    3: "harmadik",
    4: "negyedik",
    5: "ötödik",
    6: "hatodik",
    7: "hetedik",
    8: "nyolcadik",
    9: "kilencedik",
    10: "tizedik",
    20: "huszadik",
    30: "harmincadik",
    40: "negyvenedik",
    50: "ötvenedik",
    60: "hatvanadik",
    70: "hetvenedik",
    80: "nyolcvanadik",
    90: "kilencvenedik",
    100: "századik",
    1000: "ezredik",
}
_VOWELS = "aáoóuúeéiíöőüű"
_ZERO = "nulla"
_MINUS = "mínusz"
_POINT = "egész"

CARDINAL_LIMIT = ORDINAL_LIMIT = CURRENCY_LIMIT = None


def _part(n: int) -> str:
    """Spell a piece of a longer word: zero is silent and two is "két"."""
    if n == 0:
        return ""
    # n2words also says "két" at the end of a word: 102 is "százkét".
    return "két" if n == 2 else _spell(n)


def _spell(n: int) -> str:
    """Spell 1 up to a thousand times the largest scale."""
    if n < 30:
        return _BELOW_THIRTY[n]
    if n < 100:
        tens, ones = divmod(n, 10)
        return _TENS[tens] + (_BELOW_THIRTY[ones] if ones else "")
    if n < 1000:
        hundreds, rest = divmod(n, 100)
        count = "" if hundreds == 1 else _part(hundreds)
        return f"{count}száz{_part(rest)}"
    if n < 1_000_000:
        thousands, rest = divmod(n, 1000)
        count = "" if thousands == 1 else _part(thousands)
        hyphen = "-" if n > 2000 and rest else ""
        return f"{count}ezer{hyphen}{_part(rest)}"
    power = min((len(str(n)) - 1) // 3, len(_SCALES) - 1)
    count, rest = divmod(n, 1000**power)
    words = _part(count) + _SCALES[power]
    return f"{words}-{_part(rest)}" if rest else words


def _integer(n: int) -> str:
    if n < _LARGEST_SCALE:
        return _spell(n) if n else _ZERO
    # One pass per group, so that any length of number works without deep recursion.
    first, *others = reversed(split_groups(n, _LARGEST_SCALE))
    words = [_part(first)]
    for group in others:
        words.append(_SCALES[-1])
        if group:
            words.append(f"-{_part(group)}")
    return "".join(words)


def _ordinal(n: int) -> str:
    if n in _ORDINALS:
        return _ORDINALS[n]
    cardinal = _integer(n)
    if cardinal[-1] in _VOWELS:
        return f"{cardinal}dik"
    # Vowel harmony: the linking vowel follows the last vowel of the word.
    vowel = next((letter for letter in reversed(cardinal) if letter in _VOWELS), "e")
    if vowel in "aáoóuú":
        return f"{cardinal}adik"
    return f"{cardinal}ödik" if vowel in "öőüű" else f"{cardinal}edik"


@validate_options
def to_cardinal(value: Number, /) -> str:
    """Spell a number.

    >>> to_cardinal(1999), to_cardinal(2001)
    ('ezerkilencszázkilencvenkilenc', 'kétezer-egy')
    """
    negative, integer, fraction = parse_cardinal(value, CARDINAL_LIMIT)
    words = [_MINUS] if negative else []
    words.append(_integer(integer))
    if fraction:
        words += [_POINT, *fraction_words(fraction, _ZERO, _integer)]
    return " ".join(words)


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position.

    >>> to_ordinal(2), to_ordinal(103)
    ('második', 'százháromadik')
    """
    return _ordinal(parse_ordinal(value, ORDINAL_LIMIT))


@validate_options
def to_currency(value: Number, /, *, currency: str = "HUF") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(2.5)
    'kettő forint ötven fillér'
    """
    amount = parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT)
    words = [_MINUS] if amount.negative else []
    for count, noun, _ in amount.parts():
        words += [_integer(count), noun[0]]
    return " ".join(words)
