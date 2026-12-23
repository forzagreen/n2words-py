"""Czech: the decimal point agrees with the whole part, "dvě celé" but "pět celých"."""

from __future__ import annotations

from n2words._currencies import CS as CURRENCIES
from n2words._options import Gender, validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words.languages import _slavic as slavic

_UNITS = [
    "",
    *"""
    jedna dva tři čtyři pět šest sedm osm devět
    deset jedenáct dvanáct třináct čtrnáct
    patnáct šestnáct sedmnáct osmnáct devatenáct
    """.split(),
]
_TENS = """
    _ _ dvacet třicet čtyřicet padesát šedesát sedmdesát osmdesát devadesát
""".split()
_HUNDREDS = [
    "",
    "sto",
    "dvě stě",
    "tři sta",
    "čtyři sta",
    "pět set",
    "šest set",
    "sedm set",
    "osm set",
    "devět set",
]
_ZERO = "nula"
_MINUS = "mínus"
# _SCALES[i] holds the singular, few and many forms of the name of 1000 ** i.
_SCALES = [
    scale.split()
    for scale in (
        "",
        "tisíc tisíce tisíc",
        "milion miliony milionů",
        "miliarda miliardy miliard",
        "bilion biliony bilionů",
        "biliarda biliardy biliard",
        "trilion triliony trilionů",
        "triliarda triliardy triliard",
        "kvadrilion kvadriliony kvadrilionů",
        "kvadriliarda kvadriliardy kvadriliard",
    )
]

_ORDINAL_UNITS = """
    _ první druhý třetí čtvrtý pátý šestý sedmý osmý devátý
    desátý jedenáctý dvanáctý třináctý čtrnáctý
    patnáctý šestnáctý sedmnáctý osmnáctý devatenáctý
""".split()
_ORDINAL_TENS = """
    _ _ dvacátý třicátý čtyřicátý padesátý šedesátý sedmdesátý osmdesátý devadesátý
""".split()
_ORDINAL_HUNDREDS = """
    _ stý dvoustý třístý čtyřstý pětistý šestistý sedmistý osmistý devítistý
""".split()
_ORDINAL_SCALES = [
    "",
    *"""
    tisící miliontý miliardtý biliontý biliardtý
    triliontý triliardtý kvadriliontý kvadriliardtý
    """.split(),
]

CARDINAL_LIMIT = ORDINAL_LIMIT = CURRENCY_LIMIT = 1000 ** len(_SCALES)


def _below_thousand(n: int) -> str:
    return slavic.below_thousand(n, _UNITS, _TENS, _HUNDREDS)


def _agree(words: str, n: int, gender: Gender) -> str:
    """Make a final two feminine, or a lone one masculine."""
    if gender == "feminine" and n % 10 == 2 and n % 100 != 12:
        return f"{words.removesuffix('dva')}dvě"
    # n2words leaves 21, 31 and so on as "jedna" before a masculine noun.
    if gender == "masculine" and n == 1:
        return "jeden"
    return words


def _group(power: int, group: int) -> str:
    words = _below_thousand(group)
    if not power:
        return words
    scale = slavic.plural_after_one(group, _SCALES[power])
    if group == 1:
        return scale
    # The "-iarda" scales are feminine.
    if power > 1 and power % 2:
        words = _agree(words, group, "feminine")
    return f"{words} {scale}"


def _integer(n: int) -> str:
    return slavic.join_groups(n, _group) if n else _ZERO


def _counted(n: int, gender: Gender) -> str:
    return _agree(_integer(n), n, gender)


def _point(integer: int) -> str:
    if integer <= 1:
        return "celá"
    return "celé" if integer <= 4 else "celých"


def _ordinal_group(power: int, group: int) -> str:
    if not power:
        return slavic.ordinal_below_thousand(
            group,
            units=_ORDINAL_UNITS,
            tens=_TENS,
            round_tens=_ORDINAL_TENS,
            hundreds=_HUNDREDS,
            round_hundreds=_ORDINAL_HUNDREDS,
        )
    if group == 1:
        return _ORDINAL_SCALES[power]
    return f"{_below_thousand(group)} {_ORDINAL_SCALES[power]}"


@validate_options
def to_cardinal(value: Number, /) -> str:
    """Spell a number.

    >>> to_cardinal(2_000_000_000)
    'dvě miliardy'
    >>> to_cardinal(5.2)
    'pět celých dva'
    """
    number = parse_cardinal(value, CARDINAL_LIMIT, fraction_limit=CARDINAL_LIMIT)
    return slavic.cardinal(
        number, _integer, minus=_MINUS, separator=_point(number.integer), zero=_ZERO
    )


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position, in the masculine.

    >>> to_ordinal(2023)
    'dva tisíce dvacet třetí'
    """
    n = parse_ordinal(value, ORDINAL_LIMIT)
    return slavic.join_ordinal_groups(n, _group, _ordinal_group)


@validate_options
def to_currency(value: Number, /, *, currency: str = "CZK") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(2.01)
    'dvě koruny jeden haléř'
    """
    amount = parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT)
    return slavic.money(amount, _counted, slavic.plural_after_one, minus=_MINUS)
