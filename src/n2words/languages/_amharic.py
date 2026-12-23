"""Amharic grammar, shared by the Ethiopic and the Latin script."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from n2words._parsing import Cardinal, Money
from n2words._spelling import split_groups


@dataclass(frozen=True, kw_only=True, slots=True)
class Speller:
    """The words of one script, and the grammar that puts them together."""

    ones: Sequence[str]
    """0 to 9, with "" for 0."""
    ten: str
    teen: str
    """The "ten" of 11 to 19."""
    tens: Sequence[str]
    """20 to 90, at indices 2 to 9."""
    hundred: str
    scales: Sequence[str]
    """The names of the groups of three digits, starting with "" for the units."""
    zero: str
    minus: str
    point: str
    first: str
    ordinal_suffix: str

    def integer(self, n: int) -> str:
        """Spell a whole number."""
        words: list[str] = []
        for power, group in reversed(list(enumerate(split_groups(n)))):
            if not group:
                continue
            words.append(self._below_thousand(group))
            if power:
                words.append(self.scales[power])
        return " ".join(words) or self.zero

    def cardinal(self, number: Cardinal) -> str:
        """Spell any number, reading decimals digit by digit."""
        words = [self.minus] if number.negative else []
        words.append(self.integer(number.integer))
        if number.fraction:
            words.append(self.point)
            words += [self.ones[int(digit)] or self.zero for digit in number.fraction]
        return " ".join(words)

    def ordinal(self, n: int) -> str:
        """Spell a position, counting from 1."""
        return self.first if n == 1 else self.integer(n) + self.ordinal_suffix

    def money(self, amount: Money) -> str:
        """Spell an amount, leaving out the units or subunits when there are none."""
        words = [self.minus] if amount.negative else []
        # Nouns stay singular after a number.
        for count, noun, _ in amount.parts():
            words += [self.integer(count), noun[0]]
        return " ".join(words)

    def _below_thousand(self, n: int) -> str:
        hundreds, rest = divmod(n, 100)
        words = [self.ones[hundreds], self.hundred] if hundreds else []
        tens, ones = divmod(rest, 10)
        if rest == 10:
            words.append(self.ten)
        elif tens == 1:
            words += [self.teen, self.ones[ones]]
        else:
            words += filter(None, (self.tens[tens], self.ones[ones]))
        return " ".join(words)
