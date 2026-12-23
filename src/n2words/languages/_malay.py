"""What Indonesian and Malay share: "se-" for one of something, "belas" and "puluh"."""

from __future__ import annotations

from typing import NamedTuple

from n2words._parsing import Cardinal, Money
from n2words._spelling import fraction_words, split_groups


class Malay(NamedTuple):
    """The words of a standard of Malay, and the grammar that puts them together."""

    ones: list[str]
    scales: list[str]
    """scales[i] names 1000 ** i."""
    zero: str
    minus: str
    point: str
    se_scales: int
    """How many of the scales fuse with "one", counting up from the thousands."""

    def integer(self, n: int) -> str:
        """Spell a whole number."""
        words: list[str] = []
        for power, group in reversed(list(enumerate(split_groups(n)))):
            if not group:
                continue
            if not power:
                words.append(self._below_thousand(group))
            elif group == 1 and power <= self.se_scales:
                words.append(f"se{self.scales[power]}")
            else:
                words += [self._below_thousand(group), self.scales[power]]
        return " ".join(words) or self.zero

    def _below_thousand(self, n: int) -> str:
        hundreds, rest = divmod(n, 100)
        words = [self._count(hundreds, "ratus")] if hundreds else []
        if 10 < rest < 20:
            words.append(self._count(rest - 10, "belas"))
        else:
            tens, ones = divmod(rest, 10)
            if tens:
                words.append(self._count(tens, "puluh"))
            if ones:
                words.append(self.ones[ones])
        return " ".join(words)

    def _count(self, count: int, unit: str) -> str:
        """Count tens, teens or hundreds: "sepuluh", "dua puluh"."""
        return f"se{unit}" if count == 1 else f"{self.ones[count]} {unit}"

    def cardinal(self, number: Cardinal) -> str:
        """Spell any number."""
        words = [self.minus] if number.negative else []
        words.append(self.integer(number.integer))
        if number.fraction:
            words += [self.point, *fraction_words(number.fraction, self.zero, self.integer)]
        return " ".join(words)

    def ordinal(self, n: int) -> str:
        """Spell a position: "ke" before the number, except for the first."""
        return "pertama" if n == 1 else f"ke{self.integer(n)}"

    def money(self, amount: Money) -> str:
        """Spell an amount, leaving out the units or subunits when there are none."""
        words = [self.minus] if amount.negative else []
        for count, noun, _ in amount.parts():
            words += [self.integer(count), noun[0]]
        return " ".join(words)
