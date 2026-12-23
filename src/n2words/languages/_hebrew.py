"""What Modern and Biblical Hebrew have in common.

The two differ in the gender of their numerals; how those are strung together with
"ו" (and) is the same.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from typing import NamedTuple

from n2words._parsing import Cardinal, Money
from n2words._spelling import split_groups


class Forms(NamedTuple):
    """The numerals that change with gender."""

    ones: Sequence[str]
    teens: Sequence[str]
    thousands: Sequence[str]
    """1000 to 9000, which have construct forms of their own."""
    hundreds: Sequence[str]


FEMININE = Forms(
    ones=["", *"אחת שתים שלש ארבע חמש שש שבע שמונה תשע".split()],
    teens=[
        "עשר",
        "אחת עשרה",
        "שתים עשרה",
        "שלש עשרה",
        "ארבע עשרה",
        "חמש עשרה",
        "שש עשרה",
        "שבע עשרה",
        "שמונה עשרה",
        "תשע עשרה",
    ],
    thousands=[
        "",
        "אלף",
        "אלפיים",
        "שלשת אלפים",
        "ארבעת אלפים",
        "חמשת אלפים",
        "ששת אלפים",
        "שבעת אלפים",
        "שמונת אלפים",
        "תשעת אלפים",
    ],
    hundreds=[
        "",
        "מאה",
        "מאתיים",
        "שלש מאות",
        "ארבע מאות",
        "חמש מאות",
        "שש מאות",
        "שבע מאות",
        "שמונה מאות",
        "תשע מאות",
    ],
)
MASCULINE = Forms(
    ones=["", *"אחד שניים שלשה ארבעה חמשה ששה שבעה שמונה תשעה".split()],
    teens=[
        "עשרה",
        "אחד עשר",
        "שנים עשר",
        "שלשה עשר",
        "ארבעה עשר",
        "חמשה עשר",
        "ששה עשר",
        "שבעה עשר",
        "שמונה עשר",
        "תשעה עשר",
    ],
    thousands=[
        "",
        "אלף",
        "אלפיים",
        "שלשה אלפים",
        "ארבעה אלפים",
        "חמשה אלפים",
        "ששה אלפים",
        "שבעה אלפים",
        "שמונה אלפים",
        "תשעה אלפים",
    ],
    hundreds=[
        "",
        "מאה",
        "מאתיים",
        "שלשה מאות",
        "ארבעה מאות",
        "חמשה מאות",
        "ששה מאות",
        "שבעה מאות",
        "שמונה מאות",
        "תשעה מאות",
    ],
)

TENS = ["", "", *"עשרים שלשים ארבעים חמישים ששים שבעים שמונים תשעים".split()]
# SCALES[i] names 1000 ** i, and PLURALS[i] is used for more than one of them.
SCALES = ["", *"אלף מיליון מיליארד טריליון קוודרליון קווינטיליון".split()]
PLURALS = ["", *"אלפים מיליונים מיליארדים טריליונים קוודרליונים קווינטיליונים".split()]
ORDINAL_ONES = ["", *"ראשון שני שלישי רביעי חמישי שישי שביעי שמיני תשיעי".split()]
ORDINAL_TEENS = [
    "עשירי",
    "אחד עשר",
    "שנים עשר",
    "שלשה עשר",
    "ארבעה עשר",
    "חמשה עשר",
    "ששה עשר",
    "שבעה עשר",
    "שמונה עשר",
    "תשעה עשר",
]
ZERO = "אפס"
MINUS = "מינוס"
POINT = "נקודה"
AND = "ו"

CARDINAL_LIMIT = CURRENCY_LIMIT = 1000 ** len(SCALES)
# Ordinals only go as far as the millions.
ORDINAL_LIMIT = 1000**3


def _below_thousand(n: int, forms: Forms) -> list[str]:
    hundreds, rest = divmod(n, 100)
    parts = [forms.hundreds[hundreds]]
    if 10 <= rest < 20:
        parts.append(forms.teens[rest - 10])
    else:
        tens, ones = divmod(rest, 10)
        parts += [TENS[tens], forms.ones[ones]]
    return [part for part in parts if part]


def _counted(n: int, forms: Forms, and_: str) -> str:
    """Spell the count of a scale word, where every part after the first takes "and"."""
    first, *rest = _below_thousand(n, forms)
    return " ".join([first, *(and_ + part for part in rest)])


def _units(n: int, forms: Forms, and_: str) -> str:
    """Spell the last group, where only a final single digit takes "and"."""
    parts = _below_thousand(n, forms)
    if len(parts) > 1 and n % 10 and not 10 < n % 100 < 20:
        parts[-1] = and_ + parts[-1]
    return " ".join(parts)


def _group(group: int, power: int, forms: Forms, and_: str) -> str:
    """Spell a group of thousands or above, with its scale word."""
    if power == 1:
        if group < 10:
            return forms.thousands[group]
        return f"{_counted(group, forms, and_)} {SCALES[power]}"
    if group == 1:
        return SCALES[power]
    return f"{_counted(group, forms, and_)} {PLURALS[power]}"


def integer(n: int, forms: Forms, and_: str = AND) -> str:
    """Spell a whole number."""
    words: list[str] = []
    for power, group in reversed(list(enumerate(split_groups(n)))):
        if not group:
            continue
        if power:
            words.append(_group(group, power, forms, and_))
        else:
            # A lone digit after thousands or more also takes "and".
            prefix = and_ if words and group < 10 else ""
            words.append(prefix + _units(group, forms, and_))
    return " ".join(words) or ZERO


def cardinal(number: Cardinal, forms: Forms, and_: str) -> str:
    """Spell any number, reading the decimals digit by digit."""
    words = [MINUS] if number.negative else []
    words.append(integer(number.integer, forms, and_))
    if number.fraction:
        words.append(POINT)
        words += [forms.ones[int(digit)] if digit != "0" else ZERO for digit in number.fraction]
    return " ".join(words)


def _small_ordinal(n: int) -> str:
    """Spell the ordinal of 1 to 99."""
    if n < 10:
        return ORDINAL_ONES[n]
    if n < 20:
        return ORDINAL_TEENS[n - 10]
    tens, ones = divmod(n, 10)
    # n2words gives round tens the "first" of 21: 20 and 21 are both "עשרים וראשון".
    return f"{TENS[tens]} {AND}{ORDINAL_ONES[ones or 1]}"


def ordinal(n: int, forms: Forms, round_hundreds: Sequence[str]) -> str:
    """Spell a position: cardinal words, with only what is below a hundred ordinal.

    Args:
        n: The position, below ORDINAL_LIMIT.
        forms: The numerals used for thousands and millions.
        round_hundreds: The words for 100 to 900 when nothing else is said.
    """
    millions, rest = divmod(n, 1_000_000)
    thousands, below = divmod(rest, 1000)
    hundreds, small = divmod(below, 100)
    words = []
    if millions:
        words.append(_group(millions, 2, forms, AND))
    if thousands:
        words.append(_group(thousands, 1, forms, AND))
    if hundreds:
        alone = not small and not thousands
        words.append((round_hundreds if alone else forms.hundreds)[hundreds])
    if small:
        words.append(_small_ordinal(small))
    return " ".join(words)


def money(amount: Money, spell_units: Callable[[int], str]) -> str:
    """Spell an amount of masculine units and feminine subunits.

    Args:
        amount: The amount to spell.
        spell_units: Spells a number of units other than one or two.
    """
    negative, units, subunits, currency = amount
    one, many = currency.major
    words = [MINUS] if negative else []
    if units or not subunits:
        # "shekel one" but "two shekels".
        if units == 1:
            words += [one, MASCULINE.ones[1]]
        elif units == 2:
            words += [MASCULINE.ones[2], many]
        else:
            words += [spell_units(units), many]
    if subunits:
        one, many = currency.minor
        if subunits == 1:
            words += [one, FEMININE.ones[1]]
        else:
            words += [integer(subunits, FEMININE), many]
    return " ".join(words)
