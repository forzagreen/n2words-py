"""Modern Greek: thousands are counted in the feminine, "διακόσιες είκοσι μία χιλιάδες".

Anything else is counted in the neuter: 221 is "διακόσια είκοσι ένα".
"""

from __future__ import annotations

from n2words._currencies import EL as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words._spelling import plural, split_groups

_ONES = ["", *"ένα δύο τρία τέσσερα πέντε έξι επτά οκτώ εννέα".split()]
_TEENS = """
    δέκα έντεκα δώδεκα δεκατρία δεκατέσσερα δεκαπέντε δεκαέξι δεκαεπτά δεκαοκτώ δεκαεννέα
""".split()
_TENS = ["", "", *"είκοσι τριάντα σαράντα πενήντα εξήντα εβδομήντα ογδόντα ενενήντα".split()]
_HUNDREDS = [
    "",
    *"""
    εκατό διακόσια τριακόσια τετρακόσια πεντακόσια εξακόσια επτακόσια οκτακόσια εννιακόσια
    """.split(),
]
# The words above are neuter; these are their feminine forms, where they differ.
_FEMININE = {
    "ένα": "μία",
    "τρία": "τρεις",
    "τέσσερα": "τέσσερις",
    "δεκατρία": "δεκατρείς",
    "δεκατέσσερα": "δεκατέσσερις",
    **{hundred: f"{hundred[:-1]}ες" for hundred in _HUNDREDS[2:]},
}
# _SCALES[i] is the singular and plural of 1000 ** i.
_SCALES = [
    ("", ""),
    ("χίλια", "χιλιάδες"),
    *((f"{prefix}εκατομμύριο", f"{prefix}εκατομμύρια") for prefix in ("", "δισ", "τρισ")),
]

_ORDINAL_ONES = [
    "",
    *"πρώτος δεύτερος τρίτος τέταρτος πέμπτος έκτος έβδομος όγδοος ένατος".split(),
]
# Thirteenth onwards is two words, "δέκατος τρίτος".
_ORDINAL_TEENS = [
    *"δέκατος ενδέκατος δωδέκατος".split(),
    *(f"δέκατος {one}" for one in _ORDINAL_ONES[3:]),
]
_ORDINAL_TENS = [
    "",
    "",
    *"""
    εικοστός τριακοστός τεσσαρακοστός πεντηκοστός εξηκοστός εβδομηκοστός ογδοηκοστός ενενηκοστός
    """.split(),
]
_ORDINAL_HUNDREDS = [
    "",
    *"""
    εκατοστός διακοσιοστός τριακοσιοστός τετρακοσιοστός πεντακοσιοστός
    εξακοσιοστός επτακοσιοστός οκτακοσιοστός εννιακοσιοστός
    """.split(),
]
# The ordinals of 1000 ** 1 and 1000 ** 2.
_ORDINAL_SCALES = ["", "χιλιοστός", "εκατομμυριοστός"]
_ZERO = "μηδέν"
_MINUS = "μείον"
_POINT = "κόμμα"

CARDINAL_LIMIT = CURRENCY_LIMIT = 1000 ** len(_SCALES)
ORDINAL_LIMIT = 1000 ** len(_ORDINAL_SCALES)


def _hundreds(n: int) -> str:
    """Spell the hundreds of 0 to 999: "εκατό", but "εκατόν ένα"."""
    return "εκατόν" if 100 < n < 200 else _HUNDREDS[n // 100]


def _below_thousand(n: int) -> list[str]:
    words = [_hundreds(n)]
    tens, ones = divmod(n % 100, 10)
    words += [_TEENS[ones]] if tens == 1 else [_TENS[tens], _ONES[ones]]
    return [word for word in words if word]


def _group(power: int, group: int) -> list[str]:
    """Spell a group of digits and its scale word."""
    if not power:
        return _below_thousand(group)
    if power == 1:
        if group == 1:
            return [_SCALES[1][0]]
        return [*(_FEMININE.get(word, word) for word in _below_thousand(group)), _SCALES[1][1]]
    return [*_below_thousand(group), plural(group, _SCALES[power])]


def _integer(n: int) -> str:
    words: list[str] = []
    for power, group in reversed(list(enumerate(split_groups(n)))):
        if group:
            words += _group(power, group)
    return " ".join(words) or _ZERO


def _ordinal_below_thousand(n: int) -> str:
    hundreds, rest = divmod(n, 100)
    if not rest:
        return _ORDINAL_HUNDREDS[hundreds]
    words = [_hundreds(n)]
    tens, ones = divmod(rest, 10)
    words += [_ORDINAL_TEENS[ones]] if tens == 1 else [_ORDINAL_TENS[tens], _ORDINAL_ONES[ones]]
    return " ".join(filter(None, words))


def _ordinal(n: int) -> str:
    """Spell a position: only the last group of digits takes ordinal form."""
    power, group = next((i, group) for i, group in enumerate(split_groups(n)) if group)
    higher = n - group * 1000**power
    words = [_integer(higher)] if higher else []
    if not power:
        words.append(_ordinal_below_thousand(group))
    else:
        if group > 1:
            words += _below_thousand(group)
        words.append(_ORDINAL_SCALES[power])
    return " ".join(words)


@validate_options
def to_cardinal(value: Number, /) -> str:
    """Spell a number.

    >>> to_cardinal(1_221)
    'χίλια διακόσια είκοσι ένα'
    >>> to_cardinal(203_000)
    'διακόσιες τρεις χιλιάδες'
    """
    negative, integer, fraction = parse_cardinal(value, CARDINAL_LIMIT)
    words = [_MINUS] if negative else []
    words.append(_integer(integer))
    if fraction:
        words.append(_POINT)
        words += [_ONES[int(digit)] or _ZERO for digit in fraction]
    return " ".join(words)


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position, in the masculine.

    >>> to_ordinal(113)
    'εκατόν δέκατος τρίτος'
    """
    return _ordinal(parse_ordinal(value, ORDINAL_LIMIT))


@validate_options
def to_currency(value: Number, /, *, currency: str = "EUR") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(2.01)
    'δύο ευρώ ένα λεπτό'
    """
    amount = parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT)
    words = [_MINUS] if amount.negative else []
    for count, noun, _ in amount.parts():
        words += [_integer(count), plural(count, noun)]
    return " ".join(words)
