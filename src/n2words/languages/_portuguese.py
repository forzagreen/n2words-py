"""What European and Brazilian Portuguese share.

They differ in a few spellings and in the scale: Portugal counts "mil milhões" where
Brazil has a "bilhão".
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import NamedTuple

from n2words._parsing import Cardinal, Money
from n2words._spelling import fraction_words, plural, split_groups


class Dialect(NamedTuple):
    """What one side of the Atlantic says differently."""

    teens: Sequence[str]
    group: int
    """What each scale word is worth compared with the one before it."""
    scales: Sequence[str]
    """scales[i] names group ** i, in the singular."""
    ordinal_scales: Sequence[str]
    """ordinal_scales[i] is the rank of 1000 ** i."""


ONES = ["", *"um dois três quatro cinco seis sete oito nove".split()]
TENS = ["", "", *"vinte trinta quarenta cinquenta sessenta setenta oitenta noventa".split()]
HUNDREDS = [
    "",
    *"""
    cento duzentos trezentos quatrocentos quinhentos
    seiscentos setecentos oitocentos novecentos
    """.split(),
]
ZERO = "zero"
MINUS = "menos"
POINT = "vírgula"

ORDINAL_ONES = [
    "",
    *"primeiro segundo terceiro quarto quinto sexto sétimo oitavo nono".split(),
]
ORDINAL_TENS = [
    "",
    *"""
    décimo vigésimo trigésimo quadragésimo quinquagésimo
    sexagésimo septuagésimo octogésimo nonagésimo
    """.split(),
]
ORDINAL_HUNDREDS = [
    "",
    *"""
    centésimo ducentésimo tricentésimo quadringentésimo quingentésimo
    sexcentésimo septingentésimo octingentésimo nongentésimo
    """.split(),
]


def _below_thousand(n: int, dialect: Dialect) -> str:
    if n == 100:
        return "cem"
    hundreds, rest = divmod(n, 100)
    tens, ones = divmod(rest, 10)
    words = [HUNDREDS[hundreds]]
    if tens == 1:
        words.append(dialect.teens[ones])
    else:
        words += [TENS[tens], ONES[ones]]
    return " e ".join(filter(None, words))


def _takes_e(n: int) -> bool:
    """Whether "e" links a last part of 1 to 999: below 100, or a round hundred."""
    return n < 100 or n % 100 == 0


def _below_million(n: int, dialect: Dialect) -> str:
    thousands, rest = divmod(n, 1000)
    words = []
    if thousands:
        if thousands > 1:
            words.append(_below_thousand(thousands, dialect))
        words.append("mil")
    if rest:
        if words and _takes_e(rest):
            words.append("e")
        words.append(_below_thousand(rest, dialect))
    return " ".join(words)


def integer(n: int, dialect: Dialect) -> str:
    """Spell a whole number."""
    groups = split_groups(n, dialect.group)
    words: list[str] = []
    for power, group in reversed(list(enumerate(groups))):
        if not group:
            continue
        # "e" before the last group, if only one half of it says anything:
        # "um milhão e quinhentos mil".
        if words and not any(groups[:power]):
            upper, lower = divmod(group, 1000)
            if not (upper and lower) and _takes_e(upper or lower):
                words.append("e")
        scale = dialect.scales[power]
        # "mil", not "um mil", but "um milhão".
        if group > 1 or scale != "mil":
            words.append(_below_million(group, dialect))
        if scale:
            words.append(scale if group == 1 else scale.replace("ão", "ões"))
    return " ".join(words) or ZERO


def cardinal(number: Cardinal, dialect: Dialect) -> str:
    """Spell any number."""

    def spell(n: int) -> str:
        return integer(n, dialect)

    words = [MINUS] if number.negative else []
    words.append(spell(number.integer))
    if number.fraction:
        words += [POINT, *fraction_words(number.fraction, ZERO, spell)]
    return " ".join(words)


def _ordinal_below_thousand(n: int) -> str:
    hundreds, rest = divmod(n, 100)
    tens, ones = divmod(rest, 10)
    words = (ORDINAL_HUNDREDS[hundreds], ORDINAL_TENS[tens], ORDINAL_ONES[ones])
    return " ".join(filter(None, words))


def _ranked_scale(count: int, scale: str) -> str:
    """Name a scale after the first one, with an ordinal count: "segundo milésimo"."""
    if not scale:
        return _ordinal_below_thousand(count)
    if count == 1:
        return scale
    thousands, rest = divmod(count, 1000)
    words = []
    if thousands:
        words.append(_ranked_scale(thousands, "milésimo"))
    if rest:
        words.append(_ordinal_below_thousand(rest))
    return " ".join([*words, scale])


def ordinal(n: int, dialect: Dialect) -> str:
    """Spell a position.

    From 2000 on the first count is a cardinal and everything after it an ordinal:
    "dois milésimo tricentésimo". A lone count stays ordinal: "segundo milésimo".
    """
    if n < 1000:
        return _ordinal_below_thousand(n)
    groups = split_groups(n)
    if dialect.group > 1000:
        # In the long scale a "mil milhões" group is read together with the millions
        # below it, unless it leads the number and there are none.
        for power in range(3, len(groups), 2):
            if power < len(groups) - 1 or groups[power - 1]:
                groups[power - 1] += 1000 * groups[power]
                groups[power] = 0

    (count, scale), *rest = [
        (group, dialect.ordinal_scales[power])
        for power, group in reversed(list(enumerate(groups)))
        if group
    ]
    words = []
    if count > 1:
        if rest or count >= 1000:
            words.append(_below_million(count, dialect))
        else:
            words.append(_ordinal_below_thousand(count))
    words.append(scale)
    words += [_ranked_scale(*term) for term in rest]
    return " ".join(words)


def money(amount: Money, dialect: Dialect, and_: bool) -> str:
    """Spell an amount, leaving out the units or subunits when there are none."""
    parts = []
    for count, noun, _ in amount.parts():
        # "milhão" and above are nouns: "um milhão de euros".
        link = " de " if count and not count % 1_000_000 else " "
        parts.append(f"{integer(count, dialect)}{link}{plural(count, noun)}")
    words = (" e " if and_ else " ").join(parts)
    # n2words drops the sign of a negative zero here.
    negative = amount.negative and (amount.units or amount.subunits)
    return f"{MINUS} {words}" if negative else words
