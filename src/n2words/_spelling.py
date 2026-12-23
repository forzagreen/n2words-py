"""Building blocks shared by languages that otherwise have nothing in common."""

from __future__ import annotations

from collections.abc import Callable, Sequence


def split_groups(number: int, base: int = 1000) -> list[int]:
    """Split a number into groups of digits, least significant first.

    Index 0 is the units, 1 the thousands, 2 the millions, and so on for the default
    base; pass 10_000 for languages that count in myriads.

    >>> split_groups(12_000_345)
    [345, 0, 12]
    """
    groups = []
    while number:
        number, group = divmod(number, base)
        groups.append(group)
    return groups


def split_indian_groups(number: int) -> list[int]:
    """Split a number the South Asian way: three digits, then two at a time.

    Index 0 is the units, 1 the thousands, 2 the lakhs, 3 the crores, and so on.

    >>> split_indian_groups(12_34_56_789)
    [789, 56, 34, 12]
    """
    number, units = divmod(number, 1000)
    return [units, *split_groups(number, 100)]


def fraction_words(fraction: str, zero: str, spell: Callable[[int], str]) -> list[str]:
    """Read decimals as a number, naming each leading zero: .007 is "zero zero seven".

    Args:
        fraction: The digits after the decimal point.
        zero: The word for zero.
        spell: Spells the number left after the leading zeros.

    >>> fraction_words("0042", "zero", str)
    ['zero', 'zero', '42']
    """
    digits = fraction.lstrip("0")
    words = [zero] * (len(fraction) - len(digits))
    if digits:
        words.append(spell(int(digits)))
    return words


def plural(count: int, forms: Sequence[str]) -> str:
    """Pick a noun form in a language that only sets one apart from the rest.

    A noun with a single form never changes.

    >>> plural(1, ("cent", "cents")), plural(0, ("cent", "cents")), plural(7, ("euro",))
    ('cent', 'cents', 'euro')
    """
    return forms[0] if count == 1 else forms[-1]
