"""Filipino: a linker, "-ng" or "na", ties a number to the word it counts.

200 is "dalawang daan" but 900 is "siyam na daan".
"""

from __future__ import annotations

from n2words._currencies import FIL as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words._spelling import split_groups

ONES = "zero isa dalawa tatlo apat lima anim pito walo siyam".split()
TEENS = """
    sampu labinisa labindalawa labintatlo labinapat labinlima labinanum labimpito labingwalo
    labinsiyam
""".split()
TENS = ["", "", *"dalawampu tatlumpu apatnapu limampu animnapu pitumpu walumpu siyamnapu".split()]
# SCALES[i] names 1000 ** i, with the linker already attached.
SCALES = ["", *"libong milyong bilyong trilyong".split()]
ZERO = ONES[0]
MINUS = "negatibo"
POINT = "punto"

CARDINAL_LIMIT = ORDINAL_LIMIT = CURRENCY_LIMIT = 1000 ** len(SCALES)


def _link(words: str) -> str:
    """Add the linker that joins a number to what follows it."""
    if words.endswith("ng"):
        return words
    return f"{words}ng" if words.endswith(tuple("aeiou")) else f"{words} na"


def _below_thousand(n: int) -> str:
    hundreds, rest = divmod(n, 100)
    tens, ones = divmod(rest, 10)
    # n2words keeps the linked "daang" even when nothing follows: 100 is "isang daang".
    words = [_link(ONES[hundreds]), "daang"] if hundreds else []
    if tens == 1:
        words.append(TEENS[ones])
    else:
        if tens:
            # n2words links only fifty to its ones: "limampung anim".
            words.append(f"{TENS[tens]}ng" if tens == 5 and ones else TENS[tens])
        if ones:
            words.append(ONES[ones])
    return " ".join(words)


def _integer(n: int) -> str:
    words: list[str] = []
    for power, group in reversed(list(enumerate(split_groups(n)))):
        if not group:
            continue
        spelled = _below_thousand(group)
        words += [_link(spelled), SCALES[power]] if power else [spelled]
    return " ".join(words) or ZERO


def _counted(count: int, noun: str) -> str:
    # n2words says "zero piso", with no linker.
    return f"{_link(_integer(count)) if count else ZERO} {noun}"


@validate_options
def to_cardinal(value: Number, /) -> str:
    """Spell a number.

    >>> to_cardinal(2956)
    'dalawang libong siyam na daang limampung anim'
    >>> to_cardinal(3.05)
    'tatlo punto zero lima'
    """
    number = parse_cardinal(value, CARDINAL_LIMIT)
    words = [MINUS] if number.negative else []
    words.append(_integer(number.integer))
    if number.fraction:
        words += [POINT, *(ONES[int(digit)] for digit in number.fraction)]
    return " ".join(words)


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position.

    >>> to_ordinal(1), to_ordinal(2), to_ordinal(21)
    ('una', 'ikalawa', 'ika-dalawampu isa')
    """
    n = parse_ordinal(value, ORDINAL_LIMIT)
    if n <= 2:
        return "una" if n == 1 else "ikalawa"
    return f"ika-{_integer(n)}"


@validate_options
def to_currency(value: Number, /, *, currency: str = "PHP") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(2.5)
    'dalawang piso at limampung sentimo'
    """
    amount = parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT)
    words = " at ".join(_counted(count, noun[0]) for count, noun, _ in amount.parts())
    return f"{MINUS} {words}" if amount.negative else words
