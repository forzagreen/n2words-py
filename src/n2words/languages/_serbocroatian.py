"""The grammar of Croatian and Serbian, which differ only in their words.

Thousands and the "-arda" scales are feminine, "dvije tisuće", "dvije milijarde".
"""

from __future__ import annotations

from collections.abc import Sequence
from functools import partial
from typing import NamedTuple

from n2words._options import Gender
from n2words._parsing import Cardinal, Money
from n2words.languages import _slavic as slavic


class Vocabulary(NamedTuple):
    """The words of one language written in one script."""

    units: dict[Gender, list[str]]
    """The words for 0 to 19, with "" for zero."""
    tens: Sequence[str]
    hundreds: Sequence[str]
    scales: Sequence[Sequence[str]]
    """The singular, few and many forms of the name of 1000 ** i."""
    ordinal_units: Sequence[str]
    ordinal_tens: Sequence[str]
    ordinal_hundreds: Sequence[str]
    ordinal_scales: Sequence[str]
    zero: str
    minus: str
    point: str


def _scale_gender(power: int) -> Gender:
    return "feminine" if power % 2 else "masculine"


def _below_thousand(n: int, gender: Gender, words: Vocabulary) -> str:
    return slavic.below_thousand(n, words.units[gender], words.tens, words.hundreds)


def _group(power: int, group: int, *, words: Vocabulary, gender: Gender = "masculine") -> str:
    """Spell a group and its scale; gender is that of whatever the units count."""
    if not power:
        return _below_thousand(group, gender, words)
    multiplier = _below_thousand(group, _scale_gender(power), words)
    return f"{multiplier} {slavic.plural_by_last_digit(group, words.scales[power])}"


def _ordinal_group(power: int, group: int, *, words: Vocabulary) -> str:
    if not power:
        return slavic.ordinal_below_thousand(
            group,
            units=words.ordinal_units,
            tens=words.tens,
            round_tens=words.ordinal_tens,
            hundreds=words.hundreds,
            round_hundreds=words.ordinal_hundreds,
        )
    if group == 1:
        return words.ordinal_scales[power]
    multiplier = _below_thousand(group, _scale_gender(power), words)
    return f"{multiplier} {words.ordinal_scales[power]}"


def integer(n: int, gender: Gender, words: Vocabulary) -> str:
    """Spell a whole number."""
    if not n:
        return words.zero
    return slavic.join_groups(n, partial(_group, words=words, gender=gender))


def cardinal(number: Cardinal, gender: Gender, words: Vocabulary) -> str:
    """Spell any number."""
    spell = partial(integer, gender=gender, words=words)
    return slavic.cardinal(number, spell, minus=words.minus, separator=words.point, zero=words.zero)


def ordinal(n: int, words: Vocabulary) -> str:
    """Spell a position, in the masculine."""
    return slavic.join_ordinal_groups(
        n, partial(_group, words=words), partial(_ordinal_group, words=words)
    )


def money(amount: Money, words: Vocabulary, conjunction: str = "") -> str:
    """Spell an amount of money."""
    return slavic.money(
        amount,
        partial(integer, words=words),
        slavic.plural_by_last_digit,
        minus=words.minus,
        conjunction=conjunction,
    )
