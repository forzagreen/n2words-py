"""Telugu: the hundreds are plural, "two hundreds", and "one lakh" has its own "one"."""

from __future__ import annotations

from n2words._currencies import TE as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words.languages._south_asian import Speller

ONES = "ఒకటి రెండు మూడు నాలుగు ఐదు ఆరు ఏడు ఎనిమిది తొమ్మిది".split()
TENS = "ఇరవై ముప్పై నలభై యాభై అరవై డెబ్బై ఎనభై తొంభై".split()
NUMBERS = """
    సున్నా ఒకటి రెండు మూడు నాలుగు ఐదు ఆరు ఏడు ఎనిమిది తొమ్మిది
    పది పదకొండు పన్నెండు పదమూడు పద్నాలుగు పదిహేను పదహారు పదిహేడు పద్దెనిమిది పంతొమ్మిది
""".split()
NUMBERS += [f"{ten} {one}".rstrip() for ten in TENS for one in ["", *ONES]]
# The one irregular compound.
NUMBERS[21] = "ఇరవై ఒక్కటి"
# 100 is one word; the rest are "two hundreds" and so on.
HUNDREDS = ["", "వంద", *(f"{digit} వందలు" for digit in NUMBERS[2:10])]
SCALES = ["", *"వెయ్యి లక్ష కోటి అరబ్ ఖరబ్ నిల్ పడ్మ శంకు".split()]
FIRST_ORDINALS = ["", *"మొదటి రెండవ మూడవ నాలుగవ ఐదవ ఆరవ".split()]

CARDINAL_LIMIT = ORDINAL_LIMIT = CURRENCY_LIMIT = 10 * 100 ** len(SCALES)

TELUGU = Speller(
    numbers=NUMBERS,
    hundreds=HUNDREDS,
    one_before_scale="ఒక",
    scales=SCALES,
    minus="మైనస్",
    point="పాయింట్",
    first_ordinals=FIRST_ORDINALS,
    ordinal_suffix="వ",
    fraction_by_digit=True,
)


@validate_options
def to_cardinal(value: Number, /) -> str:
    """Spell a number.

    >>> to_cardinal(100_221)
    'ఒక లక్ష రెండు వందలు ఇరవై ఒక్కటి'
    """
    return TELUGU.cardinal(parse_cardinal(value, CARDINAL_LIMIT))


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position.

    >>> to_ordinal(200)
    'రెండు వందలువ'
    """
    return TELUGU.ordinal(parse_ordinal(value, ORDINAL_LIMIT))


@validate_options
def to_currency(value: Number, /, *, currency: str = "INR") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(42.5)
    'నలభై రెండు రూపాయలు యాభై పైసలు'
    """
    return TELUGU.money(parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT))
