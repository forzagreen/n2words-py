"""Basque: counts in twenties, on a long scale where "mila milioi" is a billion.

35 is "hogeita hamabost" (twenty and fifteen).
"""

from __future__ import annotations

from functools import partial

from n2words._currencies import EU as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words._spelling import fraction_words, split_groups

_BELOW_TWENTY = [
    "",
    *"""
    bat bi hiru lau bost sei zazpi zortzi bederatzi hamar
    hamaika hamabi hamahiru hamalau hamabost hamasei hamazazpi hemezortzi hemeretzi
    """.split(),
]
# Twenty, forty, sixty and eighty.
_SCORES = ["", "hogei", "berrogei", "hirurogei", "laurogei"]
_SCORES_EASTERN = ["", "hogei", "berrogei", "hiruretan hogei", "lauretan hogei"]
_HUNDREDS = [
    "",
    *"""
    ehun berrehun hirurehun laurehun bostehun seiehun zazpiehun zortziehun bederatziehun
    """.split(),
]
# _SCALES[i] names 1_000_000 ** i.
_SCALES = ["", "milioi", "bilioi", "trilioi"]
_ZERO = "zero"
_MINUS = "minus"
_POINT = "koma"

CARDINAL_LIMIT = ORDINAL_LIMIT = CURRENCY_LIMIT = 1_000_000 ** len(_SCALES)


def _variant(word: str, bortz: bool, hamazortzi: bool) -> str:
    if bortz:
        word = word.replace("bost", "bortz")
    if hamazortzi:
        word = word.replace("hemezortzi", "hamazortzi")
    return word


def _below_thousand(n: int, bortz: bool, hamazortzi: bool, hiruretan_hogei: bool) -> str:
    hundreds, rest = divmod(n, 100)
    words = [_variant(_HUNDREDS[hundreds], bortz, False)] if hundreds else []
    if 0 < rest < 20:
        words.append(_variant(_BELOW_TWENTY[rest], bortz, hamazortzi))
    elif rest:
        scores, rest = divmod(rest, 20)
        word = (_SCORES_EASTERN if hiruretan_hogei else _SCORES)[scores]
        if rest:
            word = f"{word}ta {_variant(_BELOW_TWENTY[rest], bortz, hamazortzi)}"
        words.append(word)
    return " eta ".join(words)


def _join(terms: list[str]) -> str:
    """Say "eta" before the last term, unless that term already has one."""
    *head, last = terms
    if head and " eta " not in last:
        head.append("eta")
    return " ".join([*head, last])


def _integer(n: int, bortz: bool, hamazortzi: bool, hiruretan_hogei: bool) -> str:
    if not n:
        return _ZERO
    spell = partial(
        _below_thousand, bortz=bortz, hamazortzi=hamazortzi, hiruretan_hogei=hiruretan_hogei
    )

    def below_million(group: int) -> str:
        thousands, units = divmod(group, 1000)
        terms = []
        if thousands:
            terms.append("mila" if thousands == 1 else f"{spell(thousands)} mila")
        if units:
            terms.append(spell(units))
        return _join(terms)

    terms = []
    for power, group in reversed(list(enumerate(split_groups(n, 1_000_000)))):
        if not group:
            continue
        if not power:
            terms.append(below_million(group))
        elif group == 1:
            # "one" follows its noun: "milioi bat".
            terms.append(f"{_SCALES[power]} bat")
        else:
            terms.append(f"{below_million(group)} {_SCALES[power]}")
    return _join(terms)


@validate_options
def to_cardinal(
    value: Number,
    /,
    *,
    bortz: bool = False,
    hamazortzi: bool = False,
    hiruretan_hogei: bool = False,
) -> str:
    """Spell a number.

    Args:
        value: The number to spell.
        bortz: Say "bortz" for five instead of "bost".
        hamazortzi: Say "hamazortzi" for eighteen instead of "hemezortzi".
        hiruretan_hogei: Say sixty and eighty as three and four times twenty.

    >>> to_cardinal(78)
    'hirurogeita hemezortzi'
    >>> to_cardinal(78, hamazortzi=True, hiruretan_hogei=True)
    'hiruretan hogeita hamazortzi'
    """
    negative, integer, fraction = parse_cardinal(
        value, CARDINAL_LIMIT, fraction_limit=CARDINAL_LIMIT
    )
    spell = partial(_integer, bortz=bortz, hamazortzi=hamazortzi, hiruretan_hogei=hiruretan_hogei)
    words = [_MINUS] if negative else []
    words.append(spell(integer))
    if fraction:
        words += [_POINT, *fraction_words(fraction, _ZERO, spell)]
    return " ".join(words)


@validate_options
def to_ordinal(
    value: Number,
    /,
    *,
    bortz: bool = False,
    hamazortzi: bool = False,
    hiruretan_hogei: bool = False,
) -> str:
    """Spell a position.

    Args:
        value: The position to spell.
        bortz: Say "bortz" for five instead of "bost".
        hamazortzi: Say "hamazortzi" for eighteen instead of "hemezortzi".
        hiruretan_hogei: Say sixty and eighty as three and four times twenty.

    >>> to_ordinal(1), to_ordinal(5)
    ('lehen', 'bosgarren')
    """
    n = parse_ordinal(value, ORDINAL_LIMIT)
    if n == 1:
        return "lehen"
    words = _integer(n, bortz, hamazortzi, hiruretan_hogei)
    # A scale counted once drops its "bat": "milioigarren".
    if words.endswith(tuple(f"{scale} bat" for scale in _SCALES[1:])):
        words = words.removesuffix(" bat")
    # Five loses its last consonant before the suffix.
    if words.endswith("bost"):
        words = words.removesuffix("t")
    elif words.endswith("bortz"):
        words = words.removesuffix("tz") + "z"
    return f"{words}garren"


@validate_options
def to_currency(
    value: Number,
    /,
    *,
    currency: str = "EUR",
    bortz: bool = False,
    hamazortzi: bool = False,
    hiruretan_hogei: bool = False,
) -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        currency: The ISO 4217 code of the currency.
        bortz: Say "bortz" for five instead of "bost".
        hamazortzi: Say "hamazortzi" for eighteen instead of "hemezortzi".
        hiruretan_hogei: Say sixty and eighty as three and four times twenty.

    >>> to_currency(1.02)
    'euro bat eta bi zentimo'
    """
    amount = parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT)

    def counted(count: int, noun: str) -> str:
        if count == 1:
            return f"{noun} bat"
        return f"{_integer(count, bortz, hamazortzi, hiruretan_hogei)} {noun}"

    words = " eta ".join(counted(count, noun[0]) for count, noun, _ in amount.parts())
    return f"{_MINUS} {words}" if amount.negative else words
