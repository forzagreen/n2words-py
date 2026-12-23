"""What the South Asian languages have in common.

Each has its own word for every number up to 99, and counts in thousands and then in
steps of a hundred: lakhs, crores, and so on.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from n2words._parsing import Cardinal, Money
from n2words._spelling import fraction_words, plural, split_indian_groups


def hundreds_of(numbers: Sequence[str], hundred: str) -> list[str]:
    """Name 100 to 900 where that is simply "two hundred", and so on."""
    return ["", *(f"{digit} {hundred}" for digit in numbers[1:10])]


@dataclass(frozen=True, kw_only=True, slots=True)
class Speller:
    """The words of one language, and the grammar that puts them together."""

    numbers: Sequence[str]
    """0 to 99."""
    hundreds: Sequence[str]
    """100 to 900, at indices 1 to 9."""
    scales: Sequence[str]
    """The names of the groups of digits, starting with "" for the units."""
    minus: str
    point: str
    first_ordinals: Sequence[str]
    """The irregular ordinals, each at its own index."""
    ordinal_suffix: str
    joined_hundreds: Sequence[str] | None = None
    """The hundreds as they are said when more follows, if that differs."""
    one_before_scale: str | None = None
    """"One" as it is said before "thousand", "lakh" and so on, if that differs."""
    fraction_by_digit: bool = False
    """Read decimals digit by digit rather than as a number."""

    def integer(self, n: int) -> str:
        """Spell a whole number."""
        words: list[str] = []
        for power, group in reversed(list(enumerate(split_indian_groups(n)))):
            if not group:
                continue
            if not power:
                words.append(self._below_thousand(group))
                continue
            if group == 1 and self.one_before_scale:
                words.append(self.one_before_scale)
            else:
                words.append(self.numbers[group])
            words.append(self.scales[power])
        return " ".join(words) or self.numbers[0]

    def cardinal(self, number: Cardinal) -> str:
        """Spell any number."""
        words = [self.minus] if number.negative else []
        words.append(self.integer(number.integer))
        if number.fraction:
            words.append(self.point)
            if self.fraction_by_digit:
                words += [self.numbers[int(digit)] for digit in number.fraction]
            else:
                words += fraction_words(number.fraction, self.numbers[0], self.integer)
        return " ".join(words)

    def ordinal(self, n: int) -> str:
        """Spell a position, counting from 1."""
        if n < len(self.first_ordinals):
            return self.first_ordinals[n]
        return self.integer(n) + self.ordinal_suffix

    def money(self, amount: Money) -> str:
        """Spell an amount, leaving out the units or subunits when there are none."""
        words = [self.minus] if amount.negative else []
        for count, noun, _ in amount.parts():
            words += [self.integer(count), plural(count, noun)]
        return " ".join(words)

    def _below_thousand(self, n: int) -> str:
        hundreds, rest = divmod(n, 100)
        if not hundreds:
            return self.numbers[rest]
        if not rest:
            return self.hundreds[hundreds]
        joined = self.joined_hundreds or self.hundreds
        return f"{joined[hundreds]} {self.numbers[rest]}"
