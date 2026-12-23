"""What the Slavic languages, and their Baltic neighbours, have in common.

Each group of three digits is spelled on its own, agreeing with the scale noun that
follows it, and only the last word or two of a number turn into an ordinal.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence

from n2words._options import Gender
from n2words._parsing import Cardinal, Money
from n2words._spelling import fraction_words, split_groups


def below_thousand(
    n: int, units: Sequence[str], tens: Sequence[str], hundreds: Sequence[str]
) -> str:
    """Spell 1 to 999, given the words for 0 to 19, for the tens and for the hundreds."""
    hundred, rest = divmod(n, 100)
    words = [hundreds[hundred]]
    if rest < 20:
        words.append(units[rest])
    else:
        ten, one = divmod(rest, 10)
        words += [tens[ten], units[one]]
    return " ".join(filter(None, words))


def ordinal_below_thousand(
    n: int,
    *,
    units: Sequence[str],
    tens: Sequence[str],
    round_tens: Sequence[str],
    hundreds: Sequence[str],
    round_hundreds: Sequence[str],
) -> str:
    """Spell the position 1 to 999.

    Args:
        n: The position.
        units: The ordinals for 0 to 19.
        tens: The tens as they stand before a unit, as in "twenty first".
        round_tens: The ordinals for the tens.
        hundreds: The hundreds as they stand before anything else.
        round_hundreds: The ordinals for the hundreds.
    """
    hundred, rest = divmod(n, 100)
    if not rest:
        return round_hundreds[hundred]
    words = [hundreds[hundred]]
    if rest < 20:
        words.append(units[rest])
    else:
        ten, one = divmod(rest, 10)
        words += [tens[ten], units[one]] if one else [round_tens[ten]]
    return " ".join(filter(None, words))


def plural_by_last_digit(n: int, forms: Sequence[str]) -> str:
    """Pick singular, few or many by how the count ends: 21 is singular, 11 is not.

    >>> [plural_by_last_digit(n, ("one", "few", "many")) for n in (1, 3, 11, 21, 25)]
    ['one', 'few', 'many', 'one', 'many']
    """
    if 11 <= n % 100 <= 19:
        return forms[2]
    if n % 10 == 1:
        return forms[0]
    return forms[1] if 2 <= n % 10 <= 4 else forms[2]


def plural_after_one(n: int, forms: Sequence[str]) -> str:
    """Pick singular, few or many where only 1 itself is singular.

    >>> [plural_after_one(n, ("one", "few", "many")) for n in (1, 3, 12, 21, 22)]
    ['one', 'few', 'many', 'many', 'few']
    """
    if n == 1:
        return forms[0]
    if 2 <= n % 10 <= 4 and not 10 < n % 100 <= 20:
        return forms[1]
    return forms[2]


def _nonzero_groups(n: int) -> list[tuple[int, int]]:
    """List (power of a thousand, group of digits), least significant first."""
    return [(power, group) for power, group in enumerate(split_groups(n)) if group]


def join_groups(n: int, spell_group: Callable[[int, int], str]) -> str:
    """Spell a positive number group by group, given a power of a thousand and a group."""
    return " ".join(spell_group(*part) for part in reversed(_nonzero_groups(n)))


def join_ordinal_groups(
    n: int, spell_group: Callable[[int, int], str], spell_last: Callable[[int, int], str]
) -> str:
    """Like join_groups, but the last group with anything in it is spelled as an ordinal."""
    last, *higher = _nonzero_groups(n)
    words = [spell_group(*part) for part in reversed(higher)]
    words.append(spell_last(*last))
    return " ".join(words)


def cardinal(
    number: Cardinal, spell: Callable[[int], str], *, minus: str, separator: str, zero: str
) -> str:
    """Spell any number, reading the decimals as a number of their own."""
    words = [minus] if number.negative else []
    words.append(spell(number.integer))
    if number.fraction:
        words += [separator, *fraction_words(number.fraction, zero, spell)]
    return " ".join(words)


def money(
    amount: Money,
    spell: Callable[[int, Gender], str],
    noun: Callable[[int, Sequence[str]], str],
    *,
    minus: str,
    conjunction: str = "",
) -> str:
    """Spell an amount, leaving out the units or subunits when there are none.

    Args:
        amount: The amount to spell.
        spell: Spells a count in the gender of the noun it counts.
        noun: Picks the form of a noun that goes with a count.
        minus: The word for a negative amount.
        conjunction: The word between the units and the subunits, if any.
    """
    words = (f" {conjunction} " if conjunction else " ").join(
        f"{spell(count, gender)} {noun(count, forms)}" for count, forms, gender in amount.parts()
    )
    return f"{minus} {words}" if amount.negative else words
