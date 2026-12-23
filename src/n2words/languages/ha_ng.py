"""Hausa: "da" joins the units to what comes before, so 1005 is "dubu da biyar"."""

from __future__ import annotations

from n2words._currencies import HA as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words._spelling import split_groups

ONES = ["", *"ɗaya biyu uku huɗu biyar shida bakwai takwas tara".split()]
TENS = ["", "", *"ashirin talatin arba'in hamsin sittin saba'in tamanin tis'in".split()]
# SCALES[i] names 1000 ** i.
SCALES = ["", *"dubu miliyan biliyan".split()]
ZERO = "sifiri"
MINUS = "babu"
POINT = "digo"

CARDINAL_LIMIT = ORDINAL_LIMIT = CURRENCY_LIMIT = 1000 ** len(SCALES)


def _below_thousand(n: int) -> str:
    hundreds, rest = divmod(n, 100)
    tens, ones = divmod(rest, 10)
    words = []
    if hundreds:
        # n2words puts the multiplier before "ɗari", as it does before "dubu".
        words.append(f"{ONES[hundreds]} ɗari" if hundreds > 1 else "ɗari")
    if tens == 1:
        words.append(f"sha {ONES[ones]}" if ones else "goma")
    elif tens:
        words.append(f"{TENS[tens]} da {ONES[ones]}" if ones else TENS[tens])
    elif ones:
        words.append(f"da {ONES[ones]}" if hundreds else ONES[ones])
    return " ".join(words)


def _integer(n: int) -> str:
    words: list[str] = []
    for power, group in reversed(list(enumerate(split_groups(n)))):
        if not group:
            continue
        # A single thousand is just "dubu".
        if not (power == 1 and group == 1):
            if words and group < 10:
                words.append("da")
            words.append(_below_thousand(group))
        if power:
            words.append(SCALES[power])
    return " ".join(words) or ZERO


@validate_options
def to_cardinal(value: Number, /) -> str:
    """Spell a number.

    >>> to_cardinal(1105)
    'dubu ɗari da biyar'
    >>> to_cardinal(3.05)
    'uku digo sifiri biyar'
    """
    number = parse_cardinal(value, CARDINAL_LIMIT)
    words = [MINUS] if number.negative else []
    words.append(_integer(number.integer))
    if number.fraction:
        words += [POINT, *(ONES[int(digit)] or ZERO for digit in number.fraction)]
    return " ".join(words)


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position.

    >>> to_ordinal(1), to_ordinal(12)
    ('na farko', 'na sha biyu')
    """
    n = parse_ordinal(value, ORDINAL_LIMIT)
    return "na farko" if n == 1 else f"na {_integer(n)}"


@validate_options
def to_currency(value: Number, /, *, currency: str = "NGN") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(2.5)
    'biyu naira da hamsin kobo'
    """
    amount = parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT)
    words = " da ".join(f"{_integer(count)} {noun[0]}" for count, noun, _ in amount.parts())
    return f"{MINUS} {words}" if amount.negative else words
