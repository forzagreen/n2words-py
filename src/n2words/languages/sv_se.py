"""Swedish: "och" before a final part below a hundred, and no "ett" before "hundra".

105 is "hundra och fem", 1021 is "tusen och tjugo-ett".
"""

from __future__ import annotations

from n2words._currencies import SV as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words._spelling import fraction_words, split_groups

_ONES = ["", *"ett två tre fyra fem sex sju åtta nio".split()]
_TEENS = "tio elva tolv tretton fjorton femton sexton sjutton arton nitton".split()
_TENS = ["", "", *"tjugo trettio fyrtio femtio sextio sjuttio åttio nittio".split()]
# _SCALES[i] names 1000 ** i; those from a million up add "er" in the plural.
_SCALES = [
    "",
    *"""
    tusen miljon miljard biljon biljard triljon triljard kvadriljon
    """.split(),
]
# The ordinals up to twelve.
_ORDINALS = """
    nollte första andra tredje fjärde femte sjätte sjunde åttonde nionde tionde elfte tolfte
""".split()
_ZERO = "noll"
_MINUS = "minus"
_POINT = "komma"

CARDINAL_LIMIT = ORDINAL_LIMIT = CURRENCY_LIMIT = 1000 ** len(_SCALES)


def _below_hundred(n: int) -> str:
    """Spell 0 to 99, where 0 is silent."""
    tens, ones = divmod(n, 10)
    if tens == 1:
        return _TEENS[ones]
    return "-".join(filter(None, (_TENS[tens], _ONES[ones])))


def _below_thousand(n: int) -> str:
    hundreds, rest = divmod(n, 100)
    head = ""
    if hundreds:
        head = "hundra" if hundreds == 1 else f"{_ONES[hundreds]} hundra"
    return " och ".join(filter(None, (head, _below_hundred(rest))))


def _integer(n: int, *, singular_end: bool = False) -> str:
    """Spell a whole number.

    Args:
        n: The number.
        singular_end: Keep a scale noun in last place singular, as ordinals need.
    """
    words: list[str] = []
    for power, group in reversed(list(enumerate(split_groups(n)))):
        if power == 0 or not group:
            continue
        scale = _SCALES[power]
        if power > 1 and group > 1 and not (singular_end and n % 1000**power == 0):
            scale = f"{scale}er"
        if group > 1:
            words.append(_below_thousand(group))
        elif power > 1:
            words.append("en")
        elif words and n % 1000 == 0:
            # n2words says "en miljon och tusen".
            words.append("och")
        words.append(scale)
    if units := n % 1000:
        if words and units < 100:
            words.append("och")
        words.append(_below_thousand(units))
    return " ".join(words) or _ZERO


def _amount(n: int, forms: tuple[str, ...]) -> str:
    singular, plural = forms
    return f"en {singular}" if n == 1 else f"{_integer(n)} {plural}"


@validate_options
def to_cardinal(value: Number, /) -> str:
    """Spell a number.

    >>> to_cardinal(2_000_121)
    'två miljoner hundra och tjugo-ett'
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

    >>> to_ordinal(2), to_ordinal(2_000_000)
    ('andra', 'två miljonde')
    """
    n = parse_ordinal(value, ORDINAL_LIMIT)
    # n2words adds a plain "de" past twelve: 20 is "tjugode".
    return _ORDINALS[n] if n <= 12 else f"{_integer(n, singular_end=True)}de"


@validate_options
def to_currency(value: Number, /, *, currency: str = "SEK") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(1.01)
    'en krona och ett öre'
    """
    negative, units, subunits, nouns = parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT)
    parts = []
    if units or not subunits:
        parts.append(_amount(units, nouns.major))
    if subunits:
        parts.append(f"{_integer(subunits)} {nouns.minor[0]}")
    words = " och ".join(parts)
    return f"{_MINUS} {words}" if negative else words
