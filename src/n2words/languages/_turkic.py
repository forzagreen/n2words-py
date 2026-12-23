"""What Turkish and Azerbaijani share: one grammar, two vocabularies."""

from __future__ import annotations

from typing import NamedTuple

from n2words._parsing import Cardinal, Money
from n2words._spelling import fraction_words, split_groups

# The ordinal suffix is -(I)ncI, its vowels following the last vowel of the number.
_SUFFIXES = {
    **dict.fromkeys("aı", "ıncı"),
    **dict.fromkeys("ou", "uncu"),
    **dict.fromkeys("eəi", "inci"),
    **dict.fromkeys("öü", "üncü"),
}


class Turkic(NamedTuple):
    """The words of a Turkic language, and the grammar that puts them together."""

    ones: list[str]
    tens: list[str]
    hundred: str
    scales: list[str]
    """scales[i] names 1000 ** i."""
    zero: str
    minus: str
    point: str

    def integer(self, n: int) -> str:
        """Spell a whole number."""
        words: list[str] = []
        for power, group in reversed(list(enumerate(split_groups(n)))):
            if not group:
                continue
            # "a thousand" is just "thousand", but a million keeps its "one".
            if not (power == 1 and group == 1):
                words += self._below_thousand(group)
            if power:
                words.append(self.scales[power])
        return " ".join(words) or self.zero

    def _below_thousand(self, n: int) -> list[str]:
        hundreds, rest = divmod(n, 100)
        tens, ones = divmod(rest, 10)
        words = []
        if hundreds:
            # Likewise "hundred", never "one hundred".
            if hundreds > 1:
                words.append(self.ones[hundreds])
            words.append(self.hundred)
        words += filter(None, (self.tens[tens], self.ones[ones]))
        return words

    def cardinal(self, number: Cardinal) -> str:
        """Spell any number."""
        words = [self.minus] if number.negative else []
        words.append(self.integer(number.integer))
        if number.fraction:
            words += [self.point, *fraction_words(number.fraction, self.zero, self.integer)]
        return " ".join(words)

    def ordinal(self, n: int) -> str:
        """Spell a position: one word, except up to ten where there is only one anyway."""
        word = self.integer(n).replace(" ", "")
        # The final t of "dört" softens before a vowel.
        if word.endswith("dört"):
            word = f"{word[:-1]}d"
        suffix = next(_SUFFIXES[letter] for letter in reversed(word) if letter in _SUFFIXES)
        # After a vowel the suffix loses its own: "ikinci".
        if word[-1] in _SUFFIXES:
            suffix = suffix[1:]
        return word + suffix

    def money(self, amount: Money) -> str:
        """Spell an amount, leaving out the units or subunits when there are none."""
        words = [self.minus] if amount.negative else []
        for count, noun, _ in amount.parts():
            words += [self.integer(count), noun[0]]
        return " ".join(words)
