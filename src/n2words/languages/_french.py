"""What French and Belgian French share: everything but the words for 1 to 99."""

from __future__ import annotations

from collections.abc import Sequence
from functools import partial

from n2words._parsing import Cardinal, Money
from n2words._spelling import fraction_words, plural, split_groups

UNITS = [
    "",
    *"""
    un deux trois quatre cinq six sept huit neuf dix
    onze douze treize quatorze quinze seize dix-sept dix-huit dix-neuf
    """.split(),
]


def decade(ten: str) -> list[str]:
    """List ten words counted the regular way: "vingt", "vingt et un", "vingt-deux"."""
    return [ten, f"{ten} et un", *(f"{ten}-{unit}" for unit in UNITS[2:10])]


UP_TO_69 = UNITS + [
    word for ten in "vingt trente quarante cinquante soixante".split() for word in decade(ten)
]
# Eighty-one has no "et", and only a bare eighty takes the plural "s".
EIGHTIES = ["quatre-vingts", *(f"quatre-vingt-{unit}" for unit in UNITS[1:10])]

# SCALES[i] names 1000 ** i, in the long scale.
SCALES = [
    "",
    *"""
    mille million milliard billion billiard trillion trilliard quadrillion quadrilliard
    """.split(),
]
ZERO = "zéro"
MINUS = "moins"
POINT = "virgule"


def _below_thousand(n: int, below_hundred: Sequence[str]) -> str:
    hundreds, rest = divmod(n, 100)
    if not hundreds:
        return below_hundred[rest]
    words = "cent" if hundreds == 1 else f"{UNITS[hundreds]} cent"
    if rest:
        return f"{words} {below_hundred[rest]}"
    return words if hundreds == 1 else f"{words}s"


def integer(n: int, below_hundred: Sequence[str]) -> str:
    """Spell a whole number, given the words for 0 to 99."""
    words: list[str] = []
    for power, group in reversed(list(enumerate(split_groups(n)))):
        if not group:
            continue
        spelled = _below_thousand(group, below_hundred)
        if power == 1:
            # "mille", not "un mille"; and it is a numeral, not a noun, so
            # "cents" and "vingts" lose their "s" in front of it.
            if group > 1:
                words.append(spelled[:-1] if spelled.endswith(("cents", "vingts")) else spelled)
            words.append(SCALES[power])
        else:
            words.append(spelled)
            if power:
                words.append(f"{SCALES[power]}s" if group > 1 else SCALES[power])
    return " ".join(words) or ZERO


def cardinal(
    number: Cardinal, below_hundred: Sequence[str], *, hyphenate: bool, hundred_pairing: bool
) -> str:
    """Spell any number."""
    spell = partial(integer, below_hundred=below_hundred)
    words = [MINUS] if number.negative else []
    # Only 1100 to 1999 are counted in hundreds: "onze cents", "dix-neuf cent un".
    if hundred_pairing and 1100 <= number.integer <= 1999:
        hundreds, rest = divmod(number.integer, 100)
        words += [UNITS[hundreds], f"cent {below_hundred[rest]}" if rest else "cents"]
    else:
        words.append(spell(number.integer))
    if number.fraction:
        words += [POINT, *fraction_words(number.fraction, ZERO, spell)]
    text = " ".join(words)
    return text.replace(" ", "-") if hyphenate else text


def ordinal(n: int, below_hundred: Sequence[str]) -> str:
    """Spell a position: the cardinal with "ième" on its last word."""
    if n == 1:
        return "premier"
    words = integer(n, below_hundred)
    # "un million" is a count, the rank is "millionième"; "un million unième" keeps it.
    if words.startswith("un ") and words.count(" ") == 1:
        words = words.removeprefix("un ")
    if words.endswith("cinq"):
        words += "u"
    elif words.endswith("neuf"):
        words = f"{words[:-1]}v"
    elif words.endswith(("cents", "vingts", "llions", "lliards", "e")):
        words = words[:-1]
    return f"{words}ième"


def money(amount: Money, below_hundred: Sequence[str], and_: bool) -> str:
    """Spell an amount, leaving out the units or subunits when there are none."""
    parts = []
    for count, forms, _ in amount.parts():
        # Zero is singular in French.
        noun = plural(max(count, 1), forms)
        # "million" and above are nouns: "un million d'euros", but "un million un euros".
        link = " "
        if count and not count % 1_000_000:
            link = " d'" if noun.startswith(tuple("aeiouéèê")) else " de "
        parts.append(f"{integer(count, below_hundred)}{link}{noun}")
    words = (" et " if and_ else " ").join(parts)
    return f"{MINUS} {words}" if amount.negative else words
