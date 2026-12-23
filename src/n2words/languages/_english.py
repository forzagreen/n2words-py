"""What every variant of English has in common."""

from __future__ import annotations

import re
from collections.abc import Callable, Sequence
from typing import TypeAlias

from n2words._parsing import Cardinal, Money
from n2words._spelling import fraction_words, plural, split_groups

Speller: TypeAlias = Callable[[int], str]

ONES = ["", *"one two three four five six seven eight nine".split()]
TEENS = """
    ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen
""".split()
TENS = ["", "", *"twenty thirty forty fifty sixty seventy eighty ninety".split()]
# SCALES[i] names 1000 ** i.
SCALES = [
    "",
    *"""
    thousand million billion trillion quadrillion quintillion sextillion septillion
    octillion nonillion decillion undecillion duodecillion tredecillion quattuordecillion
    quindecillion sexdecillion septendecillion octodecillion novemdecillion vigintillion
    """.split(),
]
ZERO = "zero"
MINUS = "minus"
POINT = "point"

# Every other ordinal adds "th", or turns a final "y" into "ieth".
IRREGULAR_ORDINALS = {
    "one": "first",
    "two": "second",
    "three": "third",
    "five": "fifth",
    "eight": "eighth",
    "nine": "ninth",
    "twelve": "twelfth",
}


def below_hundred(n: int) -> str:
    """Spell 1 to 99."""
    tens, ones = divmod(n, 10)
    if tens == 1:
        return TEENS[ones]
    return "-".join(filter(None, (TENS[tens], ONES[ones])))


def below_thousand(n: int, and_: bool) -> str:
    """Spell 1 to 999, optionally as "one hundred and one"."""
    hundreds, rest = divmod(n, 100)
    if not hundreds:
        return below_hundred(rest)
    words = f"{ONES[hundreds]} hundred"
    if rest:
        words += f" and {below_hundred(rest)}" if and_ else f" {below_hundred(rest)}"
    return words


def join_groups(groups: Sequence[int], scales: Sequence[str], and_: bool) -> str:
    """Spell groups of digits, least significant first, each followed by its scale."""
    words: list[str] = []
    for power, group in reversed(list(enumerate(groups))):
        if not group:
            continue
        # "one million and five", but "one million five thousand".
        if and_ and words and power == 0 and group < 100:
            words.append("and")
        words.append(below_thousand(group, and_))
        if power:
            words.append(scales[power])
    return " ".join(words) or ZERO


def integer(n: int, and_: bool) -> str:
    """Spell a whole number in thousands, millions, billions, and so on."""
    return join_groups(split_groups(n), SCALES, and_)


def integer_in_hundreds(n: int, and_: bool) -> str:
    """Spell 1100 to 9999 as "fifteen hundred", and anything else as usual."""
    if not 1100 <= n <= 9999:
        return integer(n, and_)
    hundreds, rest = divmod(n, 100)
    words = f"{below_hundred(hundreds)} hundred"
    if rest:
        words += f" and {below_hundred(rest)}" if and_ else f" {below_hundred(rest)}"
    return words


def cardinal(number: Cardinal, spell: Speller, spell_fraction: Speller | None = None) -> str:
    """Spell any number, given how to spell a whole one."""
    words = [MINUS] if number.negative else []
    words.append(spell(number.integer))
    if number.fraction:
        words += [POINT, *fraction_words(number.fraction, ZERO, spell_fraction or spell)]
    return " ".join(words)


def ordinal(cardinal: str) -> str:
    """Turn a spelled number into its ordinal, which only changes the last word.

    >>> ordinal("one hundred twenty-one"), ordinal("twelve"), ordinal("two thousand")
    ('one hundred twenty-first', 'twelfth', 'two thousandth')
    """
    *start, last = re.split(r"([ -])", cardinal)
    if last in IRREGULAR_ORDINALS:
        last = IRREGULAR_ORDINALS[last]
    elif last.endswith("y"):
        last = f"{last[:-1]}ieth"
    else:
        last = f"{last}th"
    return "".join(start) + last


def money(amount: Money, spell: Speller, and_: bool) -> str:
    """Spell an amount, leaving out the units or subunits when there are none."""
    words = (" and " if and_ else " ").join(
        f"{spell(count)} {plural(count, noun)}" for count, noun, _ in amount.parts()
    )
    return f"{MINUS} {words}" if amount.negative else words
