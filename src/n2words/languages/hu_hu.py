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
# The ordinal of a number changes only its last element.
_ORDINALS = {
    "egy": "egyedik",
    "kettő": "kettedik",
    "három": "harmadik",
    "négy": "negyedik",
    "öt": "ötödik",
    "hat": "hatodik",
    "hét": "hetedik",
    "nyolc": "nyolcadik",
    "kilenc": "kilencedik",
    "tíz": "tizedik",
    "húsz": "huszadik",
    "harminc": "harmincadik",
    "negyven": "negyvenedik",
    "ötven": "ötvenedik",
    "hatvan": "hatvanadik",
    "hetven": "hetvenedik",
    "nyolcvan": "nyolcvanadik",
    "kilencven": "kilencvenedik",
    "száz": "századik",
    "ezer": "ezredik",
    # "millió" and "milliárd" become "milliomodik" and "milliárdodik".
    **{scale: f"{scale.replace('ió', 'iom')}odik" for scale in _SCALES[2:]},
}
_ZERO = "nulla"
_MINUS = "mínusz"
_POINT = "egész"

CARDINAL_LIMIT = ORDINAL_LIMIT = CURRENCY_LIMIT = None


def _count(n: int) -> str:
    """Spell the count of a hundred or more, where two is "két" and not "kettő"."""
    return "két" if n == 2 else _spell(n)


def _spell(n: int) -> str:
    """Spell 1 up to a thousand times the largest scale. Zero is silent."""
    if n == 0:
        return ""
    if n < 30:
        return _BELOW_THIRTY[n]
    if n < 100:
        tens, ones = divmod(n, 10)
        return _TENS[tens] + _spell(ones)
    if n < 1000:
        hundreds, rest = divmod(n, 100)
        count = "" if hundreds == 1 else _count(hundreds)
        return f"{count}száz{_spell(rest)}"
    if n < 1_000_000:
        thousands, rest = divmod(n, 1000)
        count = "" if thousands == 1 else _count(thousands)
        hyphen = "-" if n > 2000 and rest else ""
        return f"{count}ezer{hyphen}{_spell(rest)}"
    power = min((len(str(n)) - 1) // 3, len(_SCALES) - 1)
    count, rest = divmod(n, 1000**power)
    words = _count(count) + _SCALES[power]
    return f"{words}-{_spell(rest)}" if rest else words


def _integer(n: int) -> str:
    if n < _LARGEST_SCALE:
        return _spell(n) or _ZERO
    # One pass per group, so that any length of number works without deep recursion.
    first, *others = reversed(split_groups(n, _LARGEST_SCALE))
    words = [_count(first)]
    for group in others:
        words.append(_SCALES[-1])
        if group:
            words.append(f"-{_spell(group)}")
    return "".join(words)


def _ordinal(n: int) -> str:
    if n <= 2:
        return "első" if n == 1 else "második"
    words = _integer(n)
    last = next(word for word in _ORDINALS if words.endswith(word))
    return words.removesuffix(last) + _ORDINALS[last]


@validate_options
def to_cardinal(value: Number, /) -> str:
    """Spell a number.

    >>> to_cardinal(1999), to_cardinal(2001)
    ('ezerkilencszázkilencvenkilenc', 'kétezer-egy')
    >>> to_cardinal(200), to_cardinal(102)
    ('kétszáz', 'százkettő')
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
    ('második', 'százharmadik')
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
