"""Malay: every scale fuses with "one", so a million is "sejuta"; 8 is "lapan"."""

from __future__ import annotations

from n2words._currencies import MS as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words.languages._malay import Malay

_SCALES = ["", *"ribu juta bilion trilion".split()]

MALAY = Malay(
    ones=["", *"satu dua tiga empat lima enam tujuh lapan sembilan".split()],
    scales=_SCALES,
    zero="sifar",
    minus="minus",
    point="perpuluhan",
    se_scales=len(_SCALES),
)

CARDINAL_LIMIT = ORDINAL_LIMIT = CURRENCY_LIMIT = 1000 ** len(_SCALES)


@validate_options
def to_cardinal(value: Number, /) -> str:
    """Spell a number.

    >>> to_cardinal(1_001_008)
    'sejuta seribu lapan'
    """
    number = parse_cardinal(value, CARDINAL_LIMIT, fraction_limit=CARDINAL_LIMIT)
    return MALAY.cardinal(number)


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position.

    >>> to_ordinal(1), to_ordinal(18)
    ('pertama', 'kelapan belas')
    """
    return MALAY.ordinal(parse_ordinal(value, ORDINAL_LIMIT))


@validate_options
def to_currency(value: Number, /, *, currency: str = "MYR") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(1.5)
    'satu ringgit lima puluh sen'
    """
    return MALAY.money(parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT))
