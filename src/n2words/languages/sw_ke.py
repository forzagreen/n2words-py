"""Swahili: the scale comes before its count, so 2000 is "elfu mbili"."""

from __future__ import annotations

from n2words._currencies import SW as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words._spelling import fraction_words, split_groups

ONES = "sifuri moja mbili tatu nne tano sita saba nane tisa".split()
TENS = [
    "",
    *"kumi ishirini thelathini arobaini hamsini sitini sabini themanini tisini".split(),
]
# SCALES[i] names 1000 ** i.
SCALES = ["", *"elfu milioni bilioni trilioni kwadrilioni kwintilioni".split()]
ZERO = ONES[0]
MINUS = "minus"
POINT = "nukta"

CARDINAL_LIMIT = ORDINAL_LIMIT = CURRENCY_LIMIT = 1000 ** len(SCALES)


def _below_hundred(n: int) -> str:
    tens, ones = divmod(n, 10)
    if not tens:
        return ONES[ones]
    return f"{TENS[tens]} na {ONES[ones]}" if ones else TENS[tens]


def _below_thousand(n: int) -> str:
    hundreds, rest = divmod(n, 100)
    if not hundreds:
        return _below_hundred(rest)
    words = f"mia {ONES[hundreds]}"
    if rest:
        words += f" na {ONES[rest]}" if rest < 10 else f" {_below_hundred(rest)}"
    return words


def _integer(n: int) -> str:
    words: list[str] = []
    for power, group in reversed(list(enumerate(split_groups(n)))):
        if not group:
            continue
        if power:
            words.append(f"{SCALES[power]} {_below_thousand(group)}")
        elif words and group < 10:
            words.append(f"na {ONES[group]}")
        elif words and group == 100:
            # After a larger number a round hundred is bare "mia".
            words.append("mia")
        else:
            words.append(_below_thousand(group))
    return " ".join(words) or ZERO


@validate_options
def to_cardinal(value: Number, /) -> str:
    """Spell a number.

    >>> to_cardinal(2025)
    'elfu mbili ishirini na tano'
    >>> to_cardinal(1100)
    'elfu moja mia'
    """
    number = parse_cardinal(value, CARDINAL_LIMIT, fraction_limit=CARDINAL_LIMIT)
    words = [MINUS] if number.negative else []
    words.append(_integer(number.integer))
    if number.fraction:
        words += [POINT, *fraction_words(number.fraction, ZERO, _integer)]
    return " ".join(words)


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position: "wa" and the number, with special words for first and second.

    >>> to_ordinal(1), to_ordinal(12)
    ('wa kwanza', 'wa kumi na mbili')
    """
    n = parse_ordinal(value, ORDINAL_LIMIT)
    if n <= 2:
        return "wa kwanza" if n == 1 else "wa pili"
    return f"wa {_integer(n)}"


@validate_options
def to_currency(value: Number, /, *, currency: str = "KES") -> str:
    """Spell an amount of money, naming the coin before the count.

    Args:
        value: The amount to spell.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(2.5)
    'shilingi mbili na senti hamsini'
    """
    amount = parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT)
    words = " na ".join(f"{noun[0]} {_integer(count)}" for count, noun, _ in amount.parts())
    return f"{MINUS} {words}" if amount.negative else words
