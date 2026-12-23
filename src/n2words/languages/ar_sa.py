"""Modern Standard Arabic, with the classical rules of the counted noun (العدد والمعدود).

A number's gender, case and the form of the noun it counts all depend on each other:
"ثلاثة ريالات" (3 riyals) but "ثلاث هللات" (3 halalas), "أحد عشر ألفاً" (11,000) but
"أحد عشر ألف ريال" (11,000 riyals).
"""

from __future__ import annotations

from functools import partial
from typing import Literal, NamedTuple, TypeAlias

from n2words._currencies import AR as CURRENCIES
from n2words._options import Gender, validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words._spelling import fraction_words, split_groups

# الإعراب: مرفوع, منصوب and مجرور.
Case: TypeAlias = Literal["nominative", "accusative", "genitive"]
# The academy-standard spelling of 100, or the traditional one found on banknotes.
HundredSpelling: TypeAlias = Literal["مئة", "مائة"]

# 1 to 19 in the form that agrees with a noun of each gender. 3 to 10 take the opposite
# gender of the noun (ثلاثة رجال, ثلاث نساء), 11 and 12 agree in both halves, and 13 to
# 19 invert the unit but agree the ten (ثلاثة عشر رجلاً, ثلاث عشرة امرأة).
ONES: dict[Gender, list[str]] = {
    "masculine": [
        "",
        "واحد",
        "اثنان",
        "ثلاثة",
        "أربعة",
        "خمسة",
        "ستة",
        "سبعة",
        "ثمانية",
        "تسعة",
        "عشرة",
        "أحد عشر",
        "اثنا عشر",
        "ثلاثة عشر",
        "أربعة عشر",
        "خمسة عشر",
        "ستة عشر",
        "سبعة عشر",
        "ثمانية عشر",
        "تسعة عشر",
    ],
    "feminine": [
        "",
        "واحدة",
        "اثنتان",
        "ثلاث",
        "أربع",
        "خمس",
        "ست",
        "سبع",
        "ثمان",
        "تسع",
        "عشر",
        "إحدى عشرة",
        "اثنتا عشرة",
        "ثلاث عشرة",
        "أربع عشرة",
        "خمس عشرة",
        "ست عشرة",
        "سبع عشرة",
        "ثماني عشرة",
        "تسع عشرة",
    ],
}
# "One" before a ten (21, 31 ...).
ONE_IN_COMPOUND: dict[Gender, str] = {"masculine": "واحد", "feminine": "إحدى"}
# The feminine 8 is a defective noun: ثمانٍ (written ثمان) in the nominative and
# genitive, ثمانيَ in the accusative, and ثماني when it heads a plural (ثماني هللات).
EIGHT_FEM_CONSTRUCT = "ثماني"
# The "ten" of 11 to 19 agrees with the noun, in cardinals and ordinals alike.
TEEN_TEN: dict[Gender, str] = {"masculine": "عشر", "feminine": "عشرة"}
# 20 to 90 without their case ending: ـون nominative, ـين oblique.
TENS_STEMS = ["", "", *"عشر ثلاث أربع خمس ست سبع ثمان تسع".split()]
TENS_ENDINGS: dict[Case, str] = {"nominative": "ون", "accusative": "ين", "genitive": "ين"}
# 300 to 900 are one word: the unit fused to the hundred (ثلاثمئة).
HUNDREDS_UNITS = ["", "", "", *"ثلاث أربع خمس ست سبع ثمان تسع".split()]
# SCALES[i] names 1000 ** i. Every one is a masculine noun.
SCALES = ["", *"ألف مليون مليار تريليون كوادريليون كوينتليون سكستيليون".split()]
# The plurals counted by 3 to 10; the other forms derive from the singular.
SCALE_PLURALS = [
    "",
    *"آلاف ملايين مليارات تريليونات كوادريليونات كوينتليونات سكستيليونات".split(),
]
# The classical ordinals are definite. "First" also has a compound form, الحادي, used in
# 11, 21 ... and before بعد; الأول only ever stands alone.
ORDINALS: dict[Gender, list[str]] = {
    "masculine": [
        "",
        *"الأول الثاني الثالث الرابع الخامس السادس السابع الثامن التاسع العاشر".split(),
    ],
    "feminine": [
        "",
        *"الأولى الثانية الثالثة الرابعة الخامسة السادسة السابعة الثامنة التاسعة العاشرة".split(),
    ],
}
ORDINAL_FIRST_COMPOUND: dict[Gender, str] = {"masculine": "الحادي", "feminine": "الحادية"}
ZERO = "صفر"
MINUS = "ناقص"
POINT = "فاصلة"
AND = "و"
AFTER = "بعد"
DEFINITE = "ال"

CARDINAL_LIMIT = ORDINAL_LIMIT = CURRENCY_LIMIT = 1000 ** len(SCALES)


class _Style(NamedTuple):
    case: Case
    hundred: HundredSpelling


class _Noun(NamedTuple):
    """A noun in the four forms that counting chooses between."""

    singular: str
    """Used after 100, 1000 and above, and in "one X"."""
    dual: str
    """In the nominative, with its ن."""
    plural: str
    """Counted by 3 to 10."""
    tamyiz: str
    """The singular accusative (تمييز) after 11 to 99."""
    gender: Gender
    counts_with_one: bool
    """Whether one is said ("ريال واحد") or the bare noun stands for it ("ألف")."""


def _scale_noun(power: int) -> _Noun:
    word = SCALES[power]
    return _Noun(word, f"{word}ان", SCALE_PLURALS[power], f"{word}اً", "masculine", False)


def _currency_noun(forms: tuple[str, ...], gender: Gender) -> _Noun:
    singular, dual, plural, tamyiz = forms
    return _Noun(singular, dual, plural, tamyiz, gender, counts_with_one=True)


def _dual(dual: str, case: Case) -> str:
    """Inflect a sound dual: ـان becomes ـين in the accusative and genitive."""
    return dual if case == "nominative" else f"{dual[:-2]}ين"


def _construct_dual(dual: str, case: Case) -> str:
    """Drop the ن of a dual heading a genitive (مضاف): "ألفا ريال", "ألفي ريال"."""
    return dual[:-2] + ("ا" if case == "nominative" else "ي")


def _one(noun: _Noun) -> str:
    return f"{noun.singular} {ONES[noun.gender][1]}" if noun.counts_with_one else noun.singular


def _below_hundred(n: int, gender: Gender, case: Case, construct: bool = False) -> list[str]:
    """Spell 1 to 99 as the parts that "و" joins.

    Args:
        n: The number.
        gender: The gender of the counted noun.
        case: The grammatical case.
        construct: Whether the number heads a genitive plural.
    """
    ones = ONES[gender]
    if n < 20:
        # Only the duals (2, and the first half of 12) and the feminine 8 decline;
        # 11 and 13 to 19 never change.
        if n == 2:
            return [_dual(ones[2], case)]
        if n == 12:
            return [f"{_construct_dual(ones[2], case)} {TEEN_TEN[gender]}"]
        if n == 8 and gender == "feminine" and (construct or case == "accusative"):
            return [EIGHT_FEM_CONSTRUCT]
        return [ones[n]]

    tens, unit = divmod(n, 10)
    tens_word = TENS_STEMS[tens] + TENS_ENDINGS[case]
    if not unit:
        return [tens_word]
    if unit == 1:
        unit_word = ONE_IN_COMPOUND[gender]
    elif unit == 2:
        unit_word = _dual(ones[2], case)
    elif unit == 8 and gender == "feminine" and case == "accusative":
        unit_word = EIGHT_FEM_CONSTRUCT
    else:
        unit_word = ones[unit]
    return [unit_word, tens_word]


def _hundreds(n: int, style: _Style, construct: bool = False) -> str:
    """Spell 100 to 900, given the hundreds digit and whether it heads the noun."""
    if n != 2:
        return HUNDREDS_UNITS[n] + style.hundred
    # The dual replaces the ة: مئة becomes مئتان, or مئتا before its noun.
    dual = f"{style.hundred[:-1]}تان"
    return _construct_dual(dual, style.case) if construct else _dual(dual, style.case)


def _group(n: int, gender: Gender, style: _Style) -> list[str]:
    """Spell 1 to 999 with no noun after it."""
    hundreds, rest = divmod(n, 100)
    parts = [_hundreds(hundreds, style)] if hundreds else []
    if rest:
        parts += _below_hundred(rest, gender, style.case)
    return parts


def _counted(n: int, noun: _Noun, style: _Style, construct: bool = False) -> list[str]:
    """Spell 1 to 999 of a noun, in the form that the last number word governs.

    With construct, the noun itself heads a following genitive, as a scale word does
    before a currency unit: its dual drops the ن and its tamyiz loses the tanwin.
    """
    dual = (_construct_dual if construct else _dual)(noun.dual, style.case)
    if n == 1:
        return [_one(noun)]
    if n == 2:
        return [dual]

    hundreds, rest = divmod(n, 100)
    if hundreds and rest <= 2:
        # The hundred takes the singular ("مئة ريال"), and a trailing one or two repeats
        # the noun ("مئة ريال وريال واحد", as in "ألف ليلة وليلة").
        head = f"{_hundreds(hundreds, style, construct=True)} {noun.singular}"
        if not rest:
            return [head]
        return [head, _one(noun) if rest == 1 else dual]

    # 3 to 10 take the plural, 11 to 99 the singular accusative ("أحد عشر ألفاً"),
    # which a construct head sheds ("أحد عشر ألف ريال").
    large = noun.singular if construct else noun.tamyiz
    form = noun.plural if rest <= 10 else large
    parts = [_hundreds(hundreds, style)] if hundreds else []
    parts += _below_hundred(rest, noun.gender, style.case, construct=rest <= 10)
    parts[-1] += f" {form}"
    return parts


def _parts(n: int, gender: Gender, style: _Style, noun: _Noun | None = None) -> list[str]:
    """Spell a positive number, counting a noun if one is given, as parts to join."""
    groups = split_groups(n)
    # Units of 1 or 2 repeat the noun after the higher groups ("ألف ريال وريال واحد").
    repeats = noun is not None and len(groups) > 1 and groups[0] in (1, 2)
    # Otherwise the noun follows the lowest group, whose scale word then heads it.
    head = next(i for i, group in enumerate(groups) if group and (i or not repeats))

    parts: list[str] = []
    for power, group in reversed(list(enumerate(groups))):
        if not group:
            continue
        if power:
            heads = noun is not None and power == head
            parts += _counted(group, _scale_noun(power), style, construct=heads)
            if noun is not None and heads:
                parts[-1] += f" {noun.singular}"
        elif noun is None:
            parts += _group(group, gender, style)
        elif repeats:
            parts.append(_one(noun) if group == 1 else _dual(noun.dual, style.case))
        else:
            parts += _counted(group, noun, style)
    return parts


def _join(parts: list[str]) -> str:
    # "و" is written as one word with what follows it.
    return f" {AND}".join(parts)


def _integer(n: int, gender: Gender, style: _Style) -> str:
    return _join(_parts(n, gender, style)) if n else ZERO


def _small_ordinal(n: int, gender: Gender, case: Case, compound: bool) -> str:
    """Spell the ordinal of 1 to 99; compound means that a hundred or more follows."""
    tens, unit = divmod(n, 10)
    unit_word = ORDINAL_FIRST_COMPOUND[gender] if unit == 1 else ORDINALS[gender][unit]
    if n <= 10:
        return unit_word if compound and n == 1 else ORDINALS[gender][n]
    if n < 20:
        return f"{unit_word} {TEEN_TEN[gender]}"
    tens_word = DEFINITE + TENS_STEMS[tens] + TENS_ENDINGS[case]
    return f"{unit_word} {AND}{tens_word}" if unit else tens_word


def _definite(n: int, style: _Style) -> str:
    """Spell the definite cardinal, with the article on every part: "الألف والمئتين"."""
    return _join([DEFINITE + part for part in _parts(n, "masculine", style)])


@validate_options
def to_cardinal(
    value: Number,
    /,
    *,
    gender: Gender = "masculine",
    case: Case = "nominative",
    hundred_spelling: HundredSpelling = "مئة",
    negative_word: str = MINUS,
) -> str:
    """Spell a number.

    Args:
        value: The number to spell.
        gender: The gender of the noun being counted.
        case: The grammatical case of the number.
        hundred_spelling: How to write 100, and with it 200 to 900.
        negative_word: The word put before a negative number.

    >>> to_cardinal(22, case="genitive")
    'اثنين وعشرين'
    >>> to_cardinal(300, hundred_spelling="مائة")
    'ثلاثمائة'
    """
    number = parse_cardinal(value, CARDINAL_LIMIT, fraction_limit=CARDINAL_LIMIT)
    spell = partial(_integer, gender=gender, style=_Style(case, hundred_spelling))
    words = [negative_word] if number.negative else []
    words.append(spell(number.integer))
    if number.fraction:
        words += [POINT, *fraction_words(number.fraction, ZERO, spell)]
    return " ".join(words)


@validate_options
def to_ordinal(
    value: Number,
    /,
    *,
    gender: Gender = "masculine",
    case: Case = "nominative",
    hundred_spelling: HundredSpelling = "مئة",
) -> str:
    """Spell a position.

    Past 99 there are no ordinal words of their own: a round hundred is the definite
    cardinal, and anything else counts "after" it, as the nights of ألف ليلة وليلة do.

    Args:
        value: The position to spell.
        gender: The gender of the noun being ranked.
        case: The grammatical case of the ordinal.
        hundred_spelling: How to write 100, and with it 200 to 900.

    >>> to_ordinal(1, gender="feminine")
    'الأولى'
    >>> to_ordinal(101)
    'الحادي بعد المئة'
    """
    n = parse_ordinal(value, ORDINAL_LIMIT)
    rest = n % 100
    base = n - rest
    style = _Style(case, hundred_spelling)
    if not base:
        return _small_ordinal(rest, gender, case, compound=False)
    if not rest:
        return _definite(base, style)
    after = _definite(base, style._replace(case="genitive"))
    return f"{_small_ordinal(rest, gender, case, compound=True)} {AFTER} {after}"


@validate_options
def to_currency(
    value: Number,
    /,
    *,
    currency: str = "SAR",
    case: Case = "nominative",
    hundred_spelling: HundredSpelling = "مئة",
) -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        currency: The ISO 4217 code of the currency.
        case: The grammatical case; after مبلغ, use the accusative or genitive.
        hundred_spelling: How to write 100, and with it 200 to 900.

    >>> to_currency(42.5)
    'اثنان وأربعون ريالاً وخمسون هللة'
    >>> to_currency(2000)
    'ألفا ريال'
    """
    amount = parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT)
    names = amount.currency
    style = _Style(case, hundred_spelling)
    major = _currency_noun(names.major, names.major_gender)
    parts: list[str] = []
    if amount.units:
        parts += _parts(amount.units, major.gender, style, major)
    elif not amount.subunits:
        parts.append(f"{ZERO} {major.singular}")
    if amount.subunits:
        minor = _currency_noun(names.minor, names.minor_gender)
        parts += _parts(amount.subunits, minor.gender, style, minor)
    words = _join(parts)
    return f"{MINUS} {words}" if amount.negative else words
