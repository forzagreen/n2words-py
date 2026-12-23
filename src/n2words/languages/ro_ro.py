"""Romanian: numbers agree in gender, and large counts take "de": "douăzeci de mii"."""

from __future__ import annotations

from functools import partial

from n2words._currencies import RO as CURRENCIES
from n2words._options import Gender, validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words._spelling import fraction_words, split_groups

# 0 to 19 in the masculine, except that n2words says the feminine "douăsprezece".
_UNITS = """
    zero unu doi trei patru cinci șase șapte opt nouă
    zece unsprezece douăsprezece treisprezece paisprezece
    cincisprezece șaisprezece șaptesprezece optsprezece nouăsprezece
""".split()
_FEMININE = {1: "una", 2: "două"}
_TENS = [
    "",
    "",
    *"douăzeci treizeci patruzeci cincizeci șaizeci șaptezeci optzeci nouăzeci".split(),
]
_HUNDREDS = [
    "",
    "o sută",
    *(f"{count} sute" for count in "două trei patru cinci șase șapte opt nouă".split()),
]
# _SCALES[i] is the singular and plural of 1000 ** i.
_SCALES = [
    ("", ""),
    ("mie", "mii"),
    ("milion", "milioane"),
    ("miliard", "miliarde"),
    *((f"{prefix}ilion", f"{prefix}ilioane") for prefix in "tr cvadr cvint sext sept oct".split()),
]
_MINUS = "minus"

_ORDINALS = [
    "",
    "primul",
    *"""
    doilea treilea patrulea cincilea șaselea șaptelea optulea nouălea
    """.split(),
]
_ORDINAL_TEENS = """
    zecelea unsprezecelea doisprezecelea treisprezecelea paisprezecelea
    cincisprezecelea șaisprezecelea șaptesprezecelea optsprezecelea nouăsprezecelea
""".split()

CARDINAL_LIMIT = CURRENCY_LIMIT = 1000 ** len(_SCALES)
# Ordinals stop where the count of millions would need a scale word of its own.
ORDINAL_LIMIT = 1000**3


def _below_hundred(n: int, feminine: bool) -> str:
    if n < 20:
        return _FEMININE.get(n, _UNITS[n]) if feminine else _UNITS[n]
    tens, ones = divmod(n, 10)
    if not ones:
        return _TENS[tens]
    return f"{_TENS[tens]} și {_below_hundred(ones, feminine)}"


def _below_thousand(n: int, feminine: bool) -> str:
    hundreds, rest = divmod(n, 100)
    words = [_HUNDREDS[hundreds]] if hundreds else []
    if rest:
        words.append(_below_hundred(rest, feminine))
    return " ".join(words)


def _scaled(count: int, power: int) -> str:
    """Count thousands, millions and so on."""
    singular, plural = _SCALES[power]
    if count == 1:
        return f"{'o' if power == 1 else 'un'} {singular}"
    # Scale words are counted in the feminine, even the masculine-looking "milioane".
    # n2words says "de" even after 101: "o sută una de mii".
    link = " de " if count >= 20 else " "
    return f"{_below_thousand(count, feminine=True)}{link}{plural}"


def _integer(n: int, gender: Gender) -> str:
    words = []
    for power, group in reversed(list(enumerate(split_groups(n)))):
        if group:
            words.append(
                _scaled(group, power) if power else _below_thousand(group, gender == "feminine")
            )
    return " ".join(words) or _UNITS[0]


def _fraction(n: int) -> str:
    # Unlike whole numbers, decimals say the masculine "doisprezece".
    if n < 1000 and n % 100 == 12:
        return _below_thousand(n, feminine=False).replace("douăsprezece", "doisprezece")
    return _integer(n, "masculine")


def _ordinal_below_hundred(n: int) -> str:
    if n == 1:
        return _ORDINALS[n]
    if n < 10:
        return f"al {_ORDINALS[n]}"
    if n < 20:
        return f"al {_ORDINAL_TEENS[n - 10]}"
    tens, ones = divmod(n, 10)
    if not ones:
        return f"al {_TENS[tens]}lea"
    # Only the last word is ordinal.
    return f"{_TENS[tens]} și {_ordinal_below_hundred(ones)}"


def _ordinal(n: int) -> str:
    words = []
    for power, rank in ((2, "al milionulea"), (1, "al miilea")):
        count, n = divmod(n, 1000**power)
        if not count:
            continue
        if n or count > 1:
            words.append(_scaled(count, power))
        if not n:
            words.append(rank)
    hundreds, rest = divmod(n, 100)
    if hundreds and not rest:
        # n2words says "al sutălea" for every round hundred, not only for 100.
        words.append("al sutălea")
    elif n:
        if hundreds:
            words.append(_HUNDREDS[hundreds])
        words.append(_ordinal_below_hundred(rest))
    return " ".join(words)


@validate_options
def to_cardinal(value: Number, /, *, gender: Gender = "masculine") -> str:
    """Spell a number.

    Args:
        value: The number to spell.
        gender: The gender of what is being counted: "unu" or "una".

    >>> to_cardinal(2_000_021)
    'două milioane douăzeci și unu'
    >>> to_cardinal(2, gender="feminine")
    'două'
    """
    number = parse_cardinal(value, CARDINAL_LIMIT, fraction_limit=CARDINAL_LIMIT)
    spell = partial(_integer, gender=gender)
    words = [_MINUS] if number.negative else []
    words.append(spell(number.integer))
    if number.fraction:
        words += ["virgulă", *fraction_words(number.fraction, _UNITS[0], _fraction)]
    return " ".join(words)


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position.

    >>> to_ordinal(1)
    'primul'
    >>> to_ordinal(1042)
    'o mie patruzeci și al doilea'
    """
    return _ordinal(parse_ordinal(value, ORDINAL_LIMIT))


@validate_options
def to_currency(value: Number, /, *, currency: str = "RON") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(2.5)
    'doi lei cincizeci de bani'
    >>> to_currency(101)
    'o sută unu lei'
    """
    amount = parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT)
    words = [_MINUS] if amount.negative else []
    for count, (singular, plural), gender in amount.parts():
        if count == 1:
            words.append(f"un {singular}")
            continue
        # "de" from 20 up, unless the count ends in 01 to 19.
        link = "de " if count >= 20 and not 0 < count % 100 < 20 else ""
        words.append(f"{_integer(count, gender)} {link}{plural}")
    return " ".join(words)
