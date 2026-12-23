"""Indian English: British wording, counted in lakhs and crores."""

from __future__ import annotations

from n2words._currencies import EN as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words._spelling import split_indian_groups
from n2words.languages import _english as english

# After the thousands, each scale is a hundred times the one before.
SCALES = ["", *"thousand lakh crore arab kharab neel padma shankh".split()]

CARDINAL_LIMIT = ORDINAL_LIMIT = CURRENCY_LIMIT = 10 * 100 ** len(SCALES)


def _integer(n: int) -> str:
    return english.join_groups(split_indian_groups(n), SCALES, and_=True)


@validate_options
def to_cardinal(value: Number, /) -> str:
    """Spell a number.

    >>> to_cardinal(12_34_567)
    'twelve lakh thirty-four thousand five hundred and sixty-seven'
    """
    number = parse_cardinal(value, CARDINAL_LIMIT, fraction_limit=CARDINAL_LIMIT)
    return english.cardinal(number, _integer)


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position.

    >>> to_ordinal(1_00_000)
    'one lakhth'
    """
    return english.ordinal(_integer(parse_ordinal(value, ORDINAL_LIMIT)))


@validate_options
def to_currency(value: Number, /, *, and_: bool = True, currency: str = "INR") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        and_: Say "and" between the units and the subunits.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(1_00_000.5)
    'one lakh rupees and fifty paise'
    """
    amount = parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT)
    return english.money(amount, _integer, and_)
