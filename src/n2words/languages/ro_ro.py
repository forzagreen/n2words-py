"""Romanian: numbers agree in gender, and large counts take "de": "douăzeci de mii"."""

from __future__ import annotations

from functools import partial

from n2words._currencies import RO as CURRENCIES
from n2words._options import Gender, validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words._spelling import fraction_words, split_groups

# 0 to 19 in the masculine.
_UNITS = """
    zero unu doi trei patru cinci șase șapte opt nouă
    zece unsprezece doisprezece treisprezece paisprezece
    cincisprezece șaisprezece șaptesprezece optsprezece nouăsprezece
""".split()
_FEMININE = {1: "una", 2: "două", 12: "douăsprezece"}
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

CARDINAL_LIMIT = ORDINAL_LIMIT = CURRENCY_LIMIT = 1000 ** len(_SCALES)


def _takes_de(count: int) -> bool:
    """Tell whether "de" follows a count: from 20 up, unless it ends in 01 to 19."""
    return count >= 20 and not 0 < count % 100 < 20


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
    link = " de " if _takes_de(count) else " "
    return f"{_below_thousand(count, feminine=True)}{link}{plural}"


def _integer(n: int, gender: Gender) -> str:
    words = []
    for power, group in reversed(list(enumerate(split_groups(n)))):
        if group:
            words.append(
                _scaled(group, power) if power else _below_thousand(group, gender == "feminine")
            )
    return " ".join(words) or _UNITS[0]


def _ordinal(n: int) -> str:
    """Wrap a number in "al" and "-lea"."""
    if n == 1:
        return "primul"
    words = _integer(n, "masculine")
    # A lone 100, 1000 or million drops its article: "al sutălea", "al milionulea".
    article, _, noun = words.partition(" ")
    if article in ("o", "un") and " " not in noun:
        words = noun
    if words.endswith("mie"):
        words = f"{words[:-1]}i"
    return f"al {words}{'lea' if words[-1] in 'aeiouăâî' else 'ulea'}"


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
        words += [
            "virgulă",
            *fraction_words(number.fraction, _UNITS[0], partial(_integer, gender="masculine")),
        ]
    return " ".join(words)


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position.

    >>> to_ordinal(1)
    'primul'
    >>> to_ordinal(1042)
    'al o mie patruzeci și doilea'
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
        link = "de " if _takes_de(count) else ""
        words.append(f"{_integer(count, gender)} {link}{plural}")
    return " ".join(words)
