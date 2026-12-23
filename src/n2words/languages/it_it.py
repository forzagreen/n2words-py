"""Italian: each group of three digits is one word, as in "duemilaventotto"."""

from __future__ import annotations

from n2words._currencies import IT as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words._spelling import fraction_words, plural, split_groups

_UNITS = """
    zero uno due tre quattro cinque sei sette otto nove
    dieci undici dodici tredici quattordici quindici sedici diciassette diciotto diciannove
""".split()
_TENS = [
    "",
    "",
    *"venti trenta quaranta cinquanta sessanta settanta ottanta novanta".split(),
]
_HUNDREDS = [
    "",
    *"""
    cento duecento trecento quattrocento cinquecento seicento settecento ottocento novecento
    """.split(),
]
# _SCALES[i] names 1000 ** i, in the long scale: "milione", "miliardo", "bilione"...
_SCALES = [
    "",
    "mille",
    *(
        prefix + ending
        for prefix in "m b tr quadr quint sest sett ott nov dec".split()
        for ending in ("ilione", "iliardo")
    ),
]
_ORDINALS = [
    "",
    *"primo secondo terzo quarto quinto sesto settimo ottavo nono decimo".split(),
]

CARDINAL_LIMIT = ORDINAL_LIMIT = CURRENCY_LIMIT = 1000 ** len(_SCALES)


def _below_hundred(n: int) -> str:
    if n < 20:
        return _UNITS[n]
    tens, ones = divmod(n, 10)
    stem = _TENS[tens]
    if not ones:
        return stem
    # The tens drop their vowel before "uno" and "otto": "ventuno", "ventotto".
    if ones in (1, 8):
        stem = stem[:-1]
    return stem + ("tré" if ones == 3 else _UNITS[ones])


def _below_thousand(n: int) -> str:
    hundreds, rest = divmod(n, 100)
    if not hundreds:
        return _below_hundred(rest)
    word = _HUNDREDS[hundreds]
    if not rest:
        return word
    # "cento" drops its vowel before "otto" and "ottanta": "centotto".
    if rest == 8 or rest // 10 == 8:
        word = word[:-1]
    return word + ("tré" if rest == 3 else _below_hundred(rest))


def _joined(n: int) -> str:
    """Spell 1 to 999 as the start of a longer word, which moves the stress off "tré"."""
    return _below_thousand(n).replace("é", "e")


def _thousands(n: int) -> str:
    return "mille" if n == 1 else f"{_joined(n)}mila"


def _integer(n: int) -> str:
    if n < 1000:
        return _below_thousand(n) if n else _UNITS[0]
    if n < 1_000_000:
        thousands, rest = divmod(n, 1000)
        word = _thousands(thousands)
        if rest:
            word += "tré" if rest == 3 else _below_thousand(rest)
        return word

    parts = []
    for power, group in reversed(list(enumerate(split_groups(n)))):
        if not group:
            continue
        if power > 1:
            count = "un" if group == 1 else _below_thousand(group)
            scale = _SCALES[power]
            parts.append(f"{count} {scale if group == 1 else scale[:-1] + 'i'}")
        else:
            parts.append(_thousands(group) if power else _below_thousand(group))
    # n2words splits thousands from units here: "un milione mille e uno".
    # A last part without a scale noun is linked with "e": "un milione e uno".
    if len(parts) > 1 and " " not in parts[-1]:
        parts.insert(-1, "e")
    return " ".join(parts)


def _ordinal(n: int) -> str:
    if n <= 10:
        return _ORDINALS[n]
    if not n % 1_000_000:
        # A round million is one word with its count: "duemilionesimo".
        power, group = next((i, group) for i, group in enumerate(split_groups(n)) if group)
        count = "" if group == 1 else _joined(group)
        word = f"{count}{_SCALES[power][:-1]}esimo"
        higher = n - group * 1000**power
        return f"{_integer(higher)} {word}" if higher else word
    words = _integer(n)
    # n2words turns a separate "e tre" into "e tresimo".
    if words.endswith("é"):
        return f"{words[:-1]}eesimo"
    if words.endswith("sei"):
        return f"{words}esimo"
    if words.endswith("mila"):
        return f"{words[:-4]}millesimo"
    return f"{words[:-1]}esimo"


@validate_options
def to_cardinal(value: Number, /) -> str:
    """Spell a number.

    >>> to_cardinal(23_023)
    'ventitremilaventitré'
    >>> to_cardinal(1_000_001)
    'un milione e uno'
    """
    number = parse_cardinal(value, CARDINAL_LIMIT, fraction_limit=CARDINAL_LIMIT)
    words = ["meno"] if number.negative else []
    words.append(_integer(number.integer))
    if number.fraction:
        words += ["virgola", *fraction_words(number.fraction, _UNITS[0], _integer)]
    return " ".join(words)


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position.

    >>> to_ordinal(2000)
    'duemillesimo'
    >>> to_ordinal(2_000_000)
    'duemilionesimo'
    """
    return _ordinal(parse_ordinal(value, ORDINAL_LIMIT))


@validate_options
def to_currency(value: Number, /, *, and_: bool = True, currency: str = "EUR") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        and_: Say "e" between the units and the subunits.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(1_000_000)
    'un milione di euro'
    >>> to_currency(1.21)
    'un euro e ventuno centesimi'
    """
    amount = parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT)
    parts = []
    for count, noun, _ in amount.parts():
        number = "un" if count == 1 else _integer(count)
        # "milione" and above are nouns: "un milione di euro".
        link = " di " if count and not count % 1_000_000 else " "
        parts.append(f"{number}{link}{plural(count, noun)}")
    words = (" e " if and_ else " ").join(parts)
    return f"meno {words}" if amount.negative else words
