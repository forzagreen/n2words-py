"""The grammar of Chinese numbers, whichever characters they are written in.

Digits are grouped in myriads (万) and hundred millions (亿), nothing separates the
words, and one "零" stands for any run of skipped places.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import NamedTuple

from n2words._parsing import Cardinal, Money

ZERO = "零"
ORDINAL_PREFIX = "第"
# Closes an amount of money that has no 分: "exactly".
EXACTLY = "整"

_WAN = 10_000
_YI = _WAN**2
# Only one 亿 is ever said, so its multiplier has to stay below itself.
LIMIT = _YI**2


class Numerals(NamedTuple):
    """One of the two sets of numerals: the everyday one, or the financial one."""

    digits: Sequence[str]
    """The words for 0 to 9."""
    places: Sequence[str]
    """Thousand, hundred and ten, then "" for the units."""


class Script(NamedTuple):
    """The words of one written form of Chinese."""

    formal: Numerals
    common: Numerals
    wan: str
    yi: str
    minus: str
    point: str

    def numerals(self, formal: bool) -> Numerals:
        return self.formal if formal else self.common


def _below_wan(n: int, numerals: Numerals) -> str:
    words: list[str] = []
    skipped = False
    for power, place in zip((1000, 100, 10, 1), numerals.places, strict=True):
        digit = n // power % 10
        if not digit:
            skipped = bool(words)
            continue
        if skipped:
            words.append(ZERO)
            skipped = False
        words.append(numerals.digits[digit] + place)
    return "".join(words)


def _below_yi(n: int, script: Script, numerals: Numerals) -> str:
    wan, rest = divmod(n, _WAN)
    if not wan:
        return _below_wan(rest, numerals)
    words = _below_wan(wan, numerals) + script.wan
    if rest:
        # n2words also says 零 after a round 万 count: 105000 is "十万零五千".
        if wan % 10 == 0 or rest < 1000:
            words += ZERO
        words += _below_wan(rest, numerals)
    return words


def integer(n: int, script: Script, formal: bool) -> str:
    """Spell a whole number below LIMIT."""
    if not n:
        return ZERO
    numerals = script.numerals(formal)
    yi, rest = divmod(n, _YI)
    if not yi:
        return _below_yi(rest, script, numerals)
    words = _below_yi(yi, script, numerals) + script.yi
    if rest:
        if rest < _YI // 10:
            words += ZERO
        words += _below_yi(rest, script, numerals)
    return words


def cardinal(number: Cardinal, script: Script, formal: bool) -> str:
    """Spell any number, reading the decimals digit by digit."""
    words = [script.minus if number.negative else "", integer(number.integer, script, formal)]
    if number.fraction:
        digits = script.numerals(formal).digits
        words += [script.point, *(digits[int(digit)] for digit in number.fraction)]
    return "".join(words)


def money(amount: Money, script: Script, formal: bool) -> str:
    """Spell an amount in units, tenths (角) and hundredths (分)."""
    negative, units, subunits, currency = amount
    digits = script.numerals(formal).digits
    jiao, fen = divmod(subunits, 10)
    tenth, hundredth = currency.minor
    words = [script.minus] if negative else []
    if units or not subunits:
        # The unit has a financial and an everyday name.
        words += [integer(units, script, formal), currency.major[0 if formal else 1]]
    if jiao:
        words += [digits[jiao], tenth]
    if not fen:
        words.append(EXACTLY)
    else:
        if units and not jiao:
            words.append(ZERO)
        words += [digits[fen], hundredth]
    return "".join(words)
