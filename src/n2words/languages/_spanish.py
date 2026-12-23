"""What Spanish has in common whether it counts in the long or the short scale."""

from __future__ import annotations

from collections.abc import Sequence
from typing import NamedTuple

from n2words._options import Gender
from n2words._parsing import Cardinal, Money
from n2words._spelling import fraction_words, plural, split_groups


class Scale(NamedTuple):
    """How numbers from a million up are named."""

    group: int
    """What each name is worth compared with the one before it."""
    names: Sequence[tuple[str, str]]
    """Singular and plural, from a million up."""

    @property
    def limit(self) -> int:
        return int(1_000_000 * self.group ** len(self.names))


UNITS = """
    cero uno dos tres cuatro cinco seis siete ocho nueve
    diez once doce trece catorce quince dieciséis diecisiete dieciocho diecinueve
    veinte veintiuno veintidós veintitrés veinticuatro
    veinticinco veintiséis veintisiete veintiocho veintinueve
""".split()
TENS = ["", "", "", *"treinta cuarenta cincuenta sesenta setenta ochenta noventa".split()]
HUNDREDS = [
    "",
    *"""
    ciento doscientos trescientos cuatrocientos quinientos
    seiscientos setecientos ochocientos novecientos
    """.split(),
]
ZERO = "cero"
MINUS = "menos"
POINT = "punto"

# Ordinals as the RAE writes them: one word up to 29th, separate words after it.
# They are masculine here; every word swaps its final "o" for "a" in the feminine.
ORDINAL_ONES = [
    "",
    *"primero segundo tercero cuarto quinto sexto séptimo octavo noveno".split(),
]
ORDINAL_TEENS = """
    décimo undécimo duodécimo decimotercero decimocuarto
    decimoquinto decimosexto decimoséptimo decimoctavo decimonoveno
""".split()
ORDINAL_TWENTIES = """
    vigésimo vigesimoprimero vigesimosegundo vigesimotercero vigesimocuarto
    vigesimoquinto vigesimosexto vigesimoséptimo vigesimoctavo vigesimonoveno
""".split()
ORDINAL_TENS = [
    "",
    *"""
    décimo vigésimo trigésimo cuadragésimo quincuagésimo
    sexagésimo septuagésimo octogésimo nonagésimo
    """.split(),
]
ORDINAL_HUNDREDS = [
    "",
    *"""
    centésimo ducentésimo tricentésimo cuadringentésimo quingentésimo
    sexcentésimo septingentésimo octingentésimo noningentésimo
    """.split(),
]
_WITHOUT_ACCENTS = str.maketrans("áéíóú", "aeiou")


def _below_hundred(n: int, feminine: bool, before_noun: bool) -> str:
    # "uno" agrees with what it counts, and shortens in front of a masculine noun.
    if feminine:
        one, twenty_one = "una", "veintiuna"
    elif before_noun:
        one, twenty_one = "un", "veintiún"
    else:
        one, twenty_one = "uno", "veintiuno"
    if n < 30:
        return {1: one, 21: twenty_one}.get(n, UNITS[n])
    tens, ones = divmod(n, 10)
    if not ones:
        return TENS[tens]
    return f"{TENS[tens]} y {one if ones == 1 else UNITS[ones]}"


def _below_thousand(n: int, feminine: bool, before_noun: bool) -> str:
    if n == 100:
        return "cien"
    hundreds, rest = divmod(n, 100)
    words = []
    if hundreds:
        word = HUNDREDS[hundreds]
        # "ciento" never changes; "doscientos" to "novecientos" agree.
        words.append(f"{word[:-2]}as" if feminine and hundreds > 1 else word)
    if rest:
        words.append(_below_hundred(rest, feminine, before_noun))
    return " ".join(words)


def _below_million(n: int, feminine: bool, before_noun: bool) -> str:
    thousands, rest = divmod(n, 1000)
    words = []
    if thousands:
        # "mil", not "un mil"; and "mil" is itself a masculine noun: "veintiún mil".
        if thousands > 1:
            words.append(_below_thousand(thousands, False, True))
        words.append("mil")
    if rest:
        words.append(_below_thousand(rest, feminine, before_noun))
    return " ".join(words)


def integer(n: int, scale: Scale, feminine: bool, before_noun: bool = False) -> str:
    """Spell a whole number; before_noun is for when it counts a noun that follows."""
    millions, rest = divmod(n, 1_000_000)
    words: list[str] = []
    for power, group in reversed(list(enumerate(split_groups(millions, scale.group)))):
        if group:
            words += [_below_million(group, False, True), plural(group, scale.names[power])]
    if rest:
        words.append(_below_million(rest, feminine, before_noun))
    return " ".join(words) or ZERO


def cardinal(number: Cardinal, scale: Scale, gender: Gender) -> str:
    """Spell any number."""

    def spell(n: int) -> str:
        return integer(n, scale, gender == "feminine")

    words = [MINUS] if number.negative else []
    words.append(spell(number.integer))
    if number.fraction:
        words += [POINT, *fraction_words(number.fraction, ZERO, spell)]
    return " ".join(words)


def _ordinal_below_thousand(n: int) -> list[str]:
    hundreds, rest = divmod(n, 100)
    tens, ones = divmod(rest, 10)
    words = [ORDINAL_HUNDREDS[hundreds]]
    if tens == 1:
        words.append(ORDINAL_TEENS[ones])
    elif tens == 2:
        words.append(ORDINAL_TWENTIES[ones])
    else:
        words += [ORDINAL_TENS[tens], ORDINAL_ONES[ones]]
    return list(filter(None, words))


def _fused_multiplier(n: int) -> str:
    """Write the count in "dosmilésimo": one word, without accents."""
    words = _below_thousand(n, False, True).replace(" y ", "i").replace(" ", "")
    return words.translate(_WITHOUT_ACCENTS)


def ordinal(n: int, gender: Gender) -> str:
    """Spell a position below a thousand million."""
    words = []
    for size, name in ((1_000_000, "millonésimo"), (1000, "milésimo")):
        count, n = divmod(n, size)
        if count:
            words.append(name if count == 1 else _fused_multiplier(count) + name)
    words += _ordinal_below_thousand(n)
    if gender == "feminine":
        words = [f"{word[:-1]}a" for word in words]
    return " ".join(words)


def money(amount: Money, scale: Scale, and_: bool) -> str:
    """Spell an amount, leaving out the units or subunits when there are none."""
    parts = []
    for count, noun, gender in amount.parts():
        words = integer(count, scale, gender == "feminine", before_noun=True)
        # "millón" and above are nouns: "un millón de euros".
        link = " de " if count and not count % 1_000_000 else " "
        parts.append(f"{words}{link}{plural(count, noun)}")
    text = (" con " if and_ else " ").join(parts)
    return f"{MINUS} {text}" if amount.negative else text
