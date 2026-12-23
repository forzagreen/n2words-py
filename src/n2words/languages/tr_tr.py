"""Turkish: "bin yüz", a thousand one hundred, needs no word for "one".

Ordinals are written as a single word: 21 is "yirmi bir" but 21st is "yirmibirinci".
"""

from __future__ import annotations

from n2words._currencies import TR as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words.languages._turkic import Turkic

TURKISH = Turkic(
    ones=["", *"bir iki üç dört beş altı yedi sekiz dokuz".split()],
    tens=["", *"on yirmi otuz kırk elli altmış yetmiş seksen doksan".split()],
    hundred="yüz",
    scales=["", *"bin milyon milyar trilyon katrilyon kentilyon".split()],
    zero="sıfır",
    minus="eksi",
    point="virgül",
)

CARDINAL_LIMIT = ORDINAL_LIMIT = CURRENCY_LIMIT = 1000 ** len(TURKISH.scales)


@validate_options
def to_cardinal(value: Number, /, *, drop_spaces: bool = False) -> str:
    """Spell a number.

    Args:
        value: The number to spell.
        drop_spaces: Write the whole number as one word.

    >>> to_cardinal(1121)
    'bin yüz yirmi bir'
    >>> to_cardinal(21, drop_spaces=True)
    'yirmibir'
    """
    number = parse_cardinal(value, CARDINAL_LIMIT, fraction_limit=CARDINAL_LIMIT)
    words = TURKISH.cardinal(number)
    return words.replace(" ", "") if drop_spaces else words


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position.

    >>> to_ordinal(4), to_ordinal(1024)
    ('dördüncü', 'binyirmidördüncü')
    """
    return TURKISH.ordinal(parse_ordinal(value, ORDINAL_LIMIT))


@validate_options
def to_currency(value: Number, /, *, currency: str = "TRY") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(1.5)
    'bir lira elli kuruş'
    """
    return TURKISH.money(parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT))
