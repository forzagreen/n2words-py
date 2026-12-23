"""European Portuguese: long scale ("mil milhões" for 10**9) and "dezasseis"."""

from __future__ import annotations

from n2words._currencies import PT_PT as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words.languages import _portuguese as portuguese

_DIALECT = portuguese.Dialect(
    teens="""
        dez onze doze treze catorze quinze dezasseis dezassete dezoito dezanove
    """.split(),
    group=1_000_000,
    scales=[
        "",
        *"""
        milhão bilião trilião quatrilião
        """.split(),
    ],
    ordinal_scales=[
        "",
        "milésimo",
        "milionésimo",
        "mil milionésimo",
        "bilionésimo",
        "mil bilionésimo",
        "trilionésimo",
    ],
)

CARDINAL_LIMIT = CURRENCY_LIMIT = _DIALECT.group ** len(_DIALECT.scales)
ORDINAL_LIMIT = 1000 ** len(_DIALECT.ordinal_scales)


@validate_options
def to_cardinal(value: Number, /) -> str:
    """Spell a number.

    >>> to_cardinal(1_500_000_000)
    'mil e quinhentos milhões'
    """
    number = parse_cardinal(value, CARDINAL_LIMIT, fraction_limit=CARDINAL_LIMIT)
    return portuguese.cardinal(number, _DIALECT)


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position.

    >>> to_ordinal(2345)
    'dois milésimo tricentésimo quadragésimo quinto'
    """
    return portuguese.ordinal(parse_ordinal(value, ORDINAL_LIMIT), _DIALECT)


@validate_options
def to_currency(value: Number, /, *, and_: bool = True, currency: str = "EUR") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        and_: Say "e" between the units and the subunits.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(1_000_000)
    'um milhão de euros'
    """
    amount = parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT)
    return portuguese.money(amount, _DIALECT, and_)
