"""Indonesian: "seratus" and "seribu" fuse with "one", but a million is "satu juta"."""

from __future__ import annotations

from n2words._currencies import ID as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words.languages._malay import Malay

INDONESIAN = Malay(
    ones=["", *"satu dua tiga empat lima enam tujuh delapan sembilan".split()],
    scales=[
        "",
        *"""
        ribu juta miliar triliun kuadriliun kuantiliun sekstiliun septiliun oktiliun noniliun
        desiliun
        """.split(),
    ],
    zero="nol",
    minus="min",
    point="koma",
    se_scales=1,
)

CARDINAL_LIMIT = ORDINAL_LIMIT = CURRENCY_LIMIT = 1000 ** len(INDONESIAN.scales)


@validate_options
def to_cardinal(value: Number, /) -> str:
    """Spell a number.

    >>> to_cardinal(1_001_111)
    'satu juta seribu seratus sebelas'
    """
    number = parse_cardinal(value, CARDINAL_LIMIT, fraction_limit=CARDINAL_LIMIT)
    return INDONESIAN.cardinal(number)


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position.

    >>> to_ordinal(1), to_ordinal(21)
    ('pertama', 'kedua puluh satu')
    """
    return INDONESIAN.ordinal(parse_ordinal(value, ORDINAL_LIMIT))


@validate_options
def to_currency(value: Number, /, *, currency: str = "IDR") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(1000)
    'seribu rupiah'
    """
    return INDONESIAN.money(parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT))
