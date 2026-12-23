"""Danish: the tens from fifty to ninety count in twenties.

55 is "femoghalvtreds": five and "half third" (two and a half) times twenty.
"""

from __future__ import annotations

from n2words._currencies import DA as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words._spelling import fraction_words, split_groups

_ONES = ["", *"et to tre fire fem seks syv otte ni".split()]
_TEENS = "ti elleve tolv tretten fjorten femten seksten sytten atten nitten".split()
_TENS = ["", "", *"tyve tredive fyrre halvtreds treds halvfjerds firs halvfems".split()]
# _SCALES[i] names 1000 ** i; those from a million up add "er" in the plural.
_SCALES = [
    "",
    *"""
    tusind million milliard billion billiard trillion trilliard quadrillion quadrilliard
    """.split(),
]
# The ordinals up to twelve.
_ORDINALS = """
    nulte første anden tredje fjerde femte sjette syvende ottende niende tiende ellevte tolvte
""".split()
_ORDINAL_TENS = [
    "",
    "",
    *"""
    tyvende tredivte fyrretyvende halvtredsindstyvende tresindstyvende
    halvfjerdsindstyvende firsindstyvende halvfemsindstyvende
    """.split(),
]
_ZERO = "nul"
_MINUS = "minus"
_POINT = "komma"

CARDINAL_LIMIT = ORDINAL_LIMIT = CURRENCY_LIMIT = 1000 ** len(_SCALES)


def _unit_before_ten(ones: int) -> str:
    # One is "en", not "et", in front of "og": "enogtyve".
    return "en" if ones == 1 else _ONES[ones]


def _below_hundred(n: int) -> str:
    """Spell 0 to 99, where 0 is silent."""
    tens, ones = divmod(n, 10)
    if tens == 0:
        return _ONES[ones]
    if tens == 1:
        return _TEENS[ones]
    if ones == 0:
        return _TENS[tens]
    return f"{_unit_before_ten(ones)}og{_TENS[tens]}"


def _below_thousand(n: int) -> str:
    hundreds, rest = divmod(n, 100)
    head = f"{_ONES[hundreds]}hundrede" if hundreds else ""
    return " og ".join(filter(None, (head, _below_hundred(rest))))


def _integer(n: int) -> str:
    words: list[str] = []
    for power, group in reversed(list(enumerate(split_groups(n)))):
        if power < 2 or not group:
            continue
        if group == 1:
            words += ["en", _SCALES[power]]
        else:
            words += [_below_thousand(group), f"{_SCALES[power]}er"]
    thousands, units = divmod(n % 1_000_000, 1000)
    if thousands:
        words.append(f"{_below_thousand(thousands)}tusind")
        if units:
            # "tusinde og fem"
            words[-1] += "e og"
    if units:
        words.append(_below_thousand(units))
    return " ".join(words) or _ZERO


def _ordinal_below_hundred(n: int) -> str:
    if n <= 12:
        return _ORDINALS[n]
    tens, ones = divmod(n, 10)
    if tens == 1:
        return f"{_TEENS[ones]}de"
    if ones == 0:
        return _ORDINAL_TENS[tens]
    return f"{_unit_before_ten(ones)}og{_ORDINAL_TENS[tens]}"


def _ordinal(n: int) -> str:
    cardinal = _integer(n)
    if rest := n % 100:
        return cardinal.removesuffix(_below_hundred(rest)) + _ordinal_below_hundred(rest)
    # n2words leaves a number ending in hundreds as it is.
    if n % 1000:
        return cardinal
    if n % 1_000_000:
        return f"{cardinal}e"
    return f"{cardinal.removesuffix('er')}te"


def _amount(n: int, forms: tuple[str, ...]) -> str:
    singular, plural = forms
    return f"en {singular}" if n == 1 else f"{_integer(n)} {plural}"


@validate_options
def to_cardinal(value: Number, /) -> str:
    """Spell a number.

    >>> to_cardinal(2_075)
    'totusinde og femoghalvfjerds'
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

    >>> to_ordinal(52), to_ordinal(2_000_000)
    ('tooghalvtredsindstyvende', 'to millionte')
    """
    return _ordinal(parse_ordinal(value, ORDINAL_LIMIT))


@validate_options
def to_currency(value: Number, /, *, currency: str = "DKK") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(1.5)
    'en krone og halvtreds øre'
    """
    negative, units, subunits, nouns = parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT)
    parts = []
    if units or not subunits:
        parts.append(_amount(units, nouns.major))
    if subunits:
        parts.append(f"{_integer(subunits)} {nouns.minor[0]}")
    words = " og ".join(parts)
    return f"{_MINUS} {words}" if negative else words
