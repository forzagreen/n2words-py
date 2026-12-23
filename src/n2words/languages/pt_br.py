"""Brazilian Portuguese: short scale ("um bilhão" for 10**9) and "dezesseis"."""

from __future__ import annotations

from n2words._currencies import PT_BR as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words.languages import _portuguese as portuguese

_DIALECT = portuguese.Dialect(
    teens="""
        dez onze doze treze quatorze quinze dezesseis dezessete dezoito dezenove
    """.split(),
    group=1000,
    scales=[
        "",
        *"""
        mil milhão bilhão trilhão quatrilhão quintilhão sextilhão setilhão
        """.split(),
    ],
    ordinal_scales=[
        "",
        "milésimo",
        "milionésimo",
        "bilionésimo",
        "trilionésimo",
        "quatrilionésimo",
        "quintilionésimo",
        "sextilionésimo",
    ],
)

CARDINAL_LIMIT = CURRENCY_LIMIT = _DIALECT.group ** len(_DIALECT.scales)
ORDINAL_LIMIT = 1000 ** len(_DIALECT.ordinal_scales)


@validate_options
def to_cardinal(value: Number, /) -> str:
    """Spell a number.

    >>> to_cardinal(1_500_000_016)
    'um bilhão quinhentos milhões e dezesseis'
    """
    number = parse_cardinal(value, CARDINAL_LIMIT, fraction_limit=CARDINAL_LIMIT)
    return portuguese.cardinal(number, _DIALECT)


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position.

    >>> to_ordinal(1001)
    'milésimo primeiro'
    """
    return portuguese.ordinal(parse_ordinal(value, ORDINAL_LIMIT), _DIALECT)


@validate_options
def to_currency(value: Number, /, *, and_: bool = True, currency: str = "BRL") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        and_: Say "e" between the units and the subunits.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(42.5)
    'quarenta e dois reais e cinquenta centavos'
    """
    amount = parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT)
    return portuguese.money(amount, _DIALECT, and_)
