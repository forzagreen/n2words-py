"""Norwegian Bokmål: "og" and commas mark the joints of a long number.

1005 is "en tusen og fem", but 1105 is "en tusen, en hundre og fem".
"""

from __future__ import annotations

from n2words._currencies import NB as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words._spelling import fraction_words, split_groups

_ONES = ["", *"en to tre fire fem seks syv åtte ni".split()]
_TEENS = "ti elleve tolv tretten fjorten femten seksten sytten atten nitten".split()
_TENS = ["", "", *"tjue tretti førti femti seksti sytti åtti nitti".split()]
# _SCALES[i] names 1000 ** i; those from a million up add "er" in the plural.
_SCALES = [
    "",
    *"""
    tusen million milliard billion billiard trillion trilliard kvadrillion kvadrilliard
    """.split(),
]
# The ordinals up to twelve.
_ORDINALS = """
    nullte første andre tredje fjerde femte sjette sjuende åttende niende tiende ellevte tolvte
""".split()
_ORDINAL_TENS = [
    "",
    "",
    *"""
    tjuende trettiende førtiende femtiende sekstiende syttiende åttiende nittiende
    """.split(),
]
_ZERO = "null"
_MINUS = "minus"
_POINT = "komma"

CARDINAL_LIMIT = ORDINAL_LIMIT = CURRENCY_LIMIT = 1000 ** len(_SCALES)


def _below_hundred(n: int) -> str:
    """Spell 0 to 99, where 0 is silent."""
    tens, ones = divmod(n, 10)
    if tens == 1:
        return _TEENS[ones]
    return _TENS[tens] + _ONES[ones]


def _below_thousand(n: int) -> str:
    hundreds, rest = divmod(n, 100)
    head = f"{_ONES[hundreds]} hundre" if hundreds else ""
    return " og ".join(filter(None, (head, _below_hundred(rest))))


def _integer(n: int) -> str:
    words: list[str] = []
    for power, group in reversed(list(enumerate(split_groups(n)))):
        if power == 0 or not group:
            continue
        scale = _SCALES[power]
        if power > 1 and group > 1:
            scale = f"{scale}er"
        words.append(f"{_below_thousand(group)} {scale}")
    if units := n % 1000:
        if words:
            if units < 100:
                words.append("og")
            elif n % 1_000_000 >= 1000:
                words[-1] += ","
        words.append(_below_thousand(units))
    return " ".join(words) or _ZERO


def _ordinal_below_hundred(n: int) -> str:
    if n <= 12:
        return _ORDINALS[n]
    tens, ones = divmod(n, 10)
    if tens == 1:
        # "tretten" becomes "trettende", "atten" "attende".
        return f"{_TEENS[ones][:-2]}ende"
    if ones == 0:
        return _ORDINAL_TENS[tens]
    return _TENS[tens] + _ORDINALS[ones]


def _ordinal(n: int) -> str:
    cardinal = _integer(n)
    if rest := n % 100:
        return cardinal.removesuffix(_below_hundred(rest)) + _ordinal_below_hundred(rest)
    if n % 1_000_000:
        return f"{cardinal}de"
    return f"{cardinal.removesuffix('er')}te"


def _amount(n: int, forms: tuple[str, ...]) -> str:
    singular, plural = forms
    return f"en {singular}" if n == 1 else f"{_integer(n)} {plural}"


@validate_options
def to_cardinal(value: Number, /) -> str:
    """Spell a number.

    >>> to_cardinal(2_000_125)
    'to millioner en hundre og tjuefem'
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

    >>> to_ordinal(21), to_ordinal(2_000_000)
    ('tjueførste', 'to millionte')
    """
    return _ordinal(parse_ordinal(value, ORDINAL_LIMIT))


@validate_options
def to_currency(value: Number, /, *, currency: str = "NOK") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(1.5)
    'en krone og femti øre'
    """
    negative, units, subunits, nouns = parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT)
    parts = []
    if units or not subunits:
        parts.append(_amount(units, nouns.major))
    if subunits:
        parts.append(f"{_integer(subunits)} {nouns.minor[0]}")
    words = " og ".join(parts)
    return f"{_MINUS} {words}" if negative else words
