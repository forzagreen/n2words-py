"""Polish: a single thousand or million is not counted, "tysiąc jeden"."""

from __future__ import annotations

from functools import partial

from n2words._currencies import PL as CURRENCIES
from n2words._options import Gender, validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words.languages import _slavic as slavic

_MASCULINE = [
    "",
    *"""
    jeden dwa trzy cztery pięć sześć siedem osiem dziewięć
    dziesięć jedenaście dwanaście trzynaście czternaście
    piętnaście szesnaście siedemnaście osiemnaście dziewiętnaście
    """.split(),
]
_UNITS: dict[Gender, list[str]] = {
    "masculine": _MASCULINE,
    "feminine": ["", "jedna", "dwie", *_MASCULINE[3:]],
}
_TENS = """
    _ _ dwadzieścia trzydzieści czterdzieści pięćdziesiąt
    sześćdziesiąt siedemdziesiąt osiemdziesiąt dziewięćdziesiąt
""".split()
_HUNDREDS = [
    "",
    *"sto dwieście trzysta czterysta pięćset sześćset siedemset osiemset dziewięćset".split(),
]
_ZERO = "zero"
_MINUS = "minus"
_POINT = "przecinek"
# _SCALES[i] holds the singular, few and many forms of the name of 1000 ** i.
_SCALES = [
    scale.split()
    for scale in (
        "",
        "tysiąc tysiące tysięcy",
        "milion miliony milionów",
        "miliard miliardy miliardów",
        "bilion biliony bilionów",
        "biliard biliardy biliardów",
        "trylion tryliony trylionów",
        "tryliard tryliardy tryliardów",
        "kwadrylion kwadryliony kwadrylionów",
        # n2words drops the "d" of the singular.
        "kwaryliard kwadryliardy kwadryliardów",
        "kwintylion kwintyliony kwintylionów",
    )
]

_ORDINAL_UNITS = """
    _ pierwszy drugi trzeci czwarty piąty szósty siódmy ósmy dziewiąty
    dziesiąty jedenasty dwunasty trzynasty czternasty
    piętnasty szesnasty siedemnasty osiemnasty dziewiętnasty
""".split()
_ORDINAL_TENS = """
    _ _ dwudziesty trzydziesty czterdziesty pięćdziesiąty
    sześćdziesiąty siedemdziesiąty osiemdziesiąty dziewięćdziesiąty
""".split()
_ORDINAL_HUNDREDS = """
    _ setny dwusetny trzechsetny czterechsetny pięćsetny
    sześćsetny siedemsetny osiemsetny dziewięćsetny
""".split()
_ORDINAL_SCALES = [
    "",
    *"tysięczny milionowy miliardowy bilionowy biliardowy trylionowy tryliardowy".split(),
]

CARDINAL_LIMIT = CURRENCY_LIMIT = 1000 ** len(_SCALES)
ORDINAL_LIMIT = 1000 ** len(_ORDINAL_SCALES)


def _below_thousand(n: int, gender: Gender = "masculine") -> str:
    return slavic.below_thousand(n, _UNITS[gender], _TENS, _HUNDREDS)


def _group(power: int, group: int) -> str:
    if not power:
        return _below_thousand(group)
    scale = slavic.plural_after_one(group, _SCALES[power])
    return scale if group == 1 else f"{_below_thousand(group)} {scale}"


def _integer(n: int, gender: Gender) -> str:
    if not n:
        return _ZERO
    # n2words honours the gender only when there is nothing above the hundreds.
    if n < 1000:
        return _below_thousand(n, gender)
    return slavic.join_groups(n, _group)


def _ordinal_group(power: int, group: int) -> str:
    if not power:
        # Both halves of a compound are ordinals: "dwudziesty pierwszy".
        return slavic.ordinal_below_thousand(
            group,
            units=_ORDINAL_UNITS,
            tens=_ORDINAL_TENS,
            round_tens=_ORDINAL_TENS,
            hundreds=_HUNDREDS,
            round_hundreds=_ORDINAL_HUNDREDS,
        )
    if group == 1:
        return _ORDINAL_SCALES[power]
    return f"{_below_thousand(group)} {_ORDINAL_SCALES[power]}"


@validate_options
def to_cardinal(value: Number, /, *, gender: Gender = "masculine") -> str:
    """Spell a number.

    Args:
        value: The number to spell.
        gender: The gender of the noun being counted, which changes one and two
            in numbers below a thousand.

    >>> to_cardinal(1_002_005)
    'milion dwa tysiące pięć'
    >>> to_cardinal(22, gender="feminine")
    'dwadzieścia dwie'
    """
    number = parse_cardinal(value, CARDINAL_LIMIT, fraction_limit=CARDINAL_LIMIT)
    spell = partial(_integer, gender=gender)
    return slavic.cardinal(number, spell, minus=_MINUS, separator=_POINT, zero=_ZERO)


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position, in the masculine.

    >>> to_ordinal(1021)
    'tysiąc dwudziesty pierwszy'
    """
    n = parse_ordinal(value, ORDINAL_LIMIT)
    return slavic.join_ordinal_groups(n, _group, _ordinal_group)


@validate_options
def to_currency(value: Number, /, *, currency: str = "PLN") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(22.05)
    'dwadzieścia dwa złote pięć groszy'
    """
    amount = parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT)
    return slavic.money(amount, _integer, slavic.plural_after_one, minus=_MINUS)
