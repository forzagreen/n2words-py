"""Dutch: units before tens, and 1100 to 9999 are usually counted in hundreds.

1104 is "elfhonderd vier" and 1 is "één", with accents to set it apart from "a".
"""

from __future__ import annotations

from functools import partial

from n2words._currencies import NL as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words._spelling import fraction_words, split_groups

_ONES = ["", *"een twee drie vier vijf zes zeven acht negen".split()]
_TEENS = """
    tien elf twaalf dertien veertien vijftien zestien zeventien achttien negentien
""".split()
_TENS = ["", "", *"twintig dertig veertig vijftig zestig zeventig tachtig negentig".split()]
# _SCALES[i] names 1000 ** i.
_SCALES = [
    "",
    *"""
    duizend miljoen miljard biljoen biljard triljoen triljard quadriljoen quadriljard
    """.split(),
]
_ORDINAL_ONES = ["", *"eerste tweede derde vierde vijfde zesde zevende achtste negende".split()]
_ZERO = "nul"
_MINUS = "min"
_POINT = "komma"

CARDINAL_LIMIT = CURRENCY_LIMIT = 1000 ** len(_SCALES)
# n2words names ordinals only as far as "triljoenste".
ORDINAL_LIMIT = 1000**7


def _below_hundred(n: int) -> str:
    """Spell 0 to 99, where 0 is silent."""
    tens, ones = divmod(n, 10)
    if tens == 0:
        return _ONES[ones]
    if tens == 1:
        return _TEENS[ones]
    if ones == 0:
        return _TENS[tens]
    # A diaeresis keeps the vowels apart: "tweeëntwintig".
    link = "ën" if _ONES[ones].endswith("e") else "en"
    return f"{_ONES[ones]}{link}{_TENS[tens]}"


def _hundreds(count: int) -> str:
    if not count:
        return ""
    return "honderd" if count == 1 else f"{_ONES[count]}honderd"


def _below_thousand(n: int, and_: bool) -> str:
    hundreds, rest = divmod(n, 100)
    # The optional "en" is only said before one to twelve.
    link = "en" if and_ and hundreds and 0 < rest < 13 else ""
    return _hundreds(hundreds) + link + _below_hundred(rest)


def _integer(n: int, and_: bool = False, pairing: bool = False) -> str:
    """Spell a whole number, with "een" unaccented."""
    hundreds, rest = divmod(n, 100)
    if pairing and 1100 <= n <= 9999 and hundreds % 10:
        words = [f"{_below_thousand(hundreds, and_)}honderd"]
    else:
        words = []
        for power, group in reversed(list(enumerate(split_groups(n)))):
            if power == 0 or not group:
                continue
            if power == 1:
                count = "" if group == 1 else _below_thousand(group, and_)
                words.append(f"{count}duizend")
            else:
                words += [_below_thousand(group, and_), _SCALES[power]]
        rest = n % 1000
    if rest:
        if and_ and words and rest < 13:
            words.append("en")
        words.append(_below_thousand(rest, and_))
    return " ".join(words) or _ZERO


def _accented(words: str) -> str:
    """Write "een" as "één" where it stands alone."""
    return " ".join("één" if word == "een" else word for word in words.split(" "))


def _spell(n: int, accent_one: bool, and_: bool, pairing: bool) -> str:
    words = _integer(n, and_, pairing)
    return _accented(words) if accent_one else words


@validate_options
def to_cardinal(
    value: Number,
    /,
    *,
    accent_one: bool = True,
    include_optional_and: bool = False,
    no_hundred_pairing: bool = False,
) -> str:
    """Spell a number.

    Args:
        value: The number to spell.
        accent_one: Write one as "één" rather than "een".
        include_optional_and: Say "en" before a final one to twelve.
        no_hundred_pairing: Count 1100 to 9999 in thousands, not in hundreds.

    >>> to_cardinal(1101)
    'elfhonderd één'
    >>> to_cardinal(1101, include_optional_and=True, no_hundred_pairing=True)
    'duizend honderdeneen'
    """
    negative, integer, fraction = parse_cardinal(
        value, CARDINAL_LIMIT, fraction_limit=CARDINAL_LIMIT
    )
    words = [_MINUS] if negative else []
    words.append(_spell(integer, accent_one, include_optional_and, not no_hundred_pairing))
    if fraction:
        spell = partial(_spell, accent_one=accent_one, and_=include_optional_and, pairing=False)
        words += [_POINT, *fraction_words(fraction, _ZERO, spell)]
    return " ".join(words)


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position.

    >>> to_ordinal(108), to_ordinal(2_000_000)
    ('honderd achtste', 'twee miljoenste')
    """
    n = parse_ordinal(value, ORDINAL_LIMIT)
    units = n % 1000
    if not units:
        return f"{_integer(n)}ste"
    words = [_integer(n - units)] if n > units else []
    hundreds, rest = divmod(units, 100)
    if not rest:
        words.append(f"{_hundreds(hundreds)}ste")
    else:
        if hundreds:
            words.append(_hundreds(hundreds))
        if rest < 10:
            words.append(_ORDINAL_ONES[rest])
        else:
            words.append(_below_hundred(rest) + ("de" if rest < 20 else "ste"))
    return " ".join(words)


@validate_options
def to_currency(value: Number, /, *, and_: bool = True, currency: str = "EUR") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        and_: Say "en" between the units and the subunits.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(1101.01)
    'duizend honderdeen euro en één cent'
    """
    amount = parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT)
    words = (" en " if and_ else " ").join(
        f"{_accented(_integer(count))} {noun[0]}" for count, noun, _ in amount.parts()
    )
    # n2words drops the sign of a negative zero here.
    negative = amount.negative and (amount.units or amount.subunits)
    return f"{_MINUS} {words}" if negative else words
