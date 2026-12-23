"""Korean with Sino-Korean numerals, counted in myriads: 12345 is "만 이천삼백사십오"."""

from __future__ import annotations

from n2words._currencies import KO as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words._spelling import fraction_words, split_groups
from n2words.languages.ja_jp import below_myriad

DIGITS = ["", *"일 이 삼 사 오 육 칠 팔 구".split()]
PLACES = ("천", "백", "십", "")
# SCALES[i] names 10_000 ** i.
SCALES = ["", *"만 억 조 경 해 자 양".split()]
ZERO = "영"
MINUS = "마이너스"
POINT = "점"
ORDINAL_PREFIX = "제"

CARDINAL_LIMIT = ORDINAL_LIMIT = CURRENCY_LIMIT = 10_000 ** len(SCALES)


def _integer(n: int) -> str:
    words = ""
    for power, group in reversed(list(enumerate(split_groups(n, 10_000)))):
        if not group:
            continue
        # "만", not "일만", though 억 and above do take their "일".
        if group == 1 and power == 1:
            # n2words puts no space before a bare 만: 100_010_000 is "일억만".
            words += SCALES[power]
        else:
            space = " " if words else ""
            words += f"{space}{below_myriad(group, DIGITS, PLACES)}{SCALES[power]}"
    return words or ZERO


@validate_options
def to_cardinal(value: Number, /) -> str:
    """Spell a number.

    >>> to_cardinal(10_021)
    '만 이십일'
    >>> to_cardinal("-3.05")
    '마이너스 삼 점 영 오'
    """
    number = parse_cardinal(value, CARDINAL_LIMIT, fraction_limit=CARDINAL_LIMIT)
    words = [MINUS] if number.negative else []
    words.append(_integer(number.integer))
    if number.fraction:
        words += [POINT, *fraction_words(number.fraction, ZERO, _integer)]
    return " ".join(words)


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position.

    >>> to_ordinal(10)
    '제십'
    """
    return ORDINAL_PREFIX + _integer(parse_ordinal(value, ORDINAL_LIMIT))


@validate_options
def to_currency(value: Number, /, *, currency: str = "KRW") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(-1000)
    '마이너스 천원'
    """
    negative, units, _, names = parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT)
    words = _integer(units) + names.major[0]
    return f"{MINUS} {words}" if negative else words
