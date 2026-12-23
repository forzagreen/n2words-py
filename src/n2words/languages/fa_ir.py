"""Persian: parts are joined with "و" ("and"), as in "بیست و یک" for twenty-one."""

from __future__ import annotations

from n2words._currencies import FA as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words._spelling import fraction_words, split_groups

# 0 to 19, the first of them left empty.
ONES = [
    "",
    *"""
    یک دو سه چهار پنج شش هفت هشت نه ده
    یازده دوازده سیزده چهارده پانزده شانزده هفده هجده نوزده
    """.split(),
]
TENS = ["", "", *"بیست سی چهل پنجاه شصت هفتاد هشتاد نود".split()]
HUNDREDS = ["", *"صد دویست سیصد چهارصد پانصد ششصد هفتصد هشتصد نهصد".split()]
THOUSAND = "هزار"
MILLION = "میلیون"
MILLIARD = "میلیارد"
ZERO = "صفر"
MINUS = "منفی"
POINT = "ممیّز"
AND = " و "
# Ordinals of 1 to 9; 1 to 3 are irregular.
FIRST_ORDINALS = ["", *"اول دوم سوم چهارم پنجم ششم هفتم هشتم نهم".split()]

CARDINAL_LIMIT = ORDINAL_LIMIT = CURRENCY_LIMIT = None


def _below_thousand(n: int) -> str:
    hundreds, rest = divmod(n, 100)
    words = [HUNDREDS[hundreds]]
    if rest < 20:
        words.append(ONES[rest])
    else:
        tens, ones = divmod(rest, 10)
        words += [TENS[tens], ONES[ones]]
    return AND.join(filter(None, words))


def _below_milliard(n: int) -> str:
    millions, rest = divmod(n, 1_000_000)
    thousands, units = divmod(rest, 1000)
    words = []
    if millions:
        words.append(f"{_below_thousand(millions)} {MILLION}")
    if thousands:
        # A single thousand is just "thousand", not "one thousand".
        count = f"{_below_thousand(thousands)} " if thousands > 1 else ""
        words.append(count + THOUSAND)
    if units:
        words.append(_below_thousand(units))
    return AND.join(words)


def _integer(n: int) -> str:
    if not n:
        return ZERO
    # There is no word past the milliard, so larger numbers count milliards of milliards.
    *lower, highest = split_groups(n, 1_000_000_000)
    words = [_below_milliard(highest)]
    for group in reversed(lower):
        words.append(f" {MILLIARD}")
        if group:
            words.append(AND + _below_milliard(group))
    return "".join(words)


@validate_options
def to_cardinal(value: Number, /) -> str:
    """Spell a number.

    >>> to_cardinal(1021)
    'هزار و بیست و یک'
    """
    number = parse_cardinal(value, CARDINAL_LIMIT)
    words = [MINUS] if number.negative else []
    words.append(_integer(number.integer))
    if number.fraction:
        words += [POINT, *fraction_words(number.fraction, ZERO, _integer)]
    return " ".join(words)


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position.

    >>> to_ordinal(23)
    'بیست و سوم'
    """
    n = parse_ordinal(value, ORDINAL_LIMIT)
    if n < len(FIRST_ORDINALS):
        return FIRST_ORDINALS[n]
    cardinal = _integer(n)
    start, space, last = cardinal.rpartition(" ")
    if last == ONES[3]:
        return start + space + FIRST_ORDINALS[3]
    # "Thirty" ends in a vowel, so the suffix is written apart, after a zero-width non-joiner.
    if last == TENS[3]:
        return f"{cardinal}\u200cام"
    return f"{cardinal}م"


@validate_options
def to_currency(value: Number, /, *, currency: str = "IRR") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(2500)
    'دو هزار و پانصد ریال'
    """
    negative, units, _, names = parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT)
    words = [MINUS] if negative else []
    words += [_integer(units), names.major[0]]
    return " ".join(words)
