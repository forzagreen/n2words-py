"""Tamil: the hundreds are single words that change form when more follows."""

from __future__ import annotations

from n2words._currencies import TA as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words.languages._south_asian import Speller

# The nineties are two words: தொண்ணூற்று, then the digit.
NUMBERS = """
    பூஜ்ஜியம் ஒன்று இரண்டு மூன்று நான்கு ஐந்து ஆறு ஏழு எட்டு ஒன்பது
    பத்து பதினொன்று பன்னிரண்டு பதிமூன்று பதினான்கு பதினைந்து பதினாறு பதினேழு பதினெட்டு பத்தொன்பது
    இருபது இருபத்தொன்று இருபத்திரண்டு இருபத்திமூன்று இருபத்திநான்கு இருபத்தைந்து இருபத்தாறு இருபத்தேழு இருபத்தெட்டு இருபத்தொன்பது
    முப்பது முப்பத்தொன்று முப்பத்திரண்டு முப்பத்திமூன்று முப்பத்திநான்கு முப்பத்தைந்து முப்பத்தாறு முப்பத்தேழு முப்பத்தெட்டு முப்பத்தொன்பது
    நாற்பது நாற்பத்தொன்று நாற்பத்திரண்டு நாற்பத்திமூன்று நாற்பத்திநான்கு நாற்பத்தைந்து நாற்பத்தாறு நாற்பத்தேழு நாற்பத்தெட்டு நாற்பத்தொன்பது
    ஐம்பது ஐம்பத்தொன்று ஐம்பத்திரண்டு ஐம்பத்திமூன்று ஐம்பத்திநான்கு ஐம்பத்தைந்து ஐம்பத்தாறு ஐம்பத்தேழு ஐம்பத்தெட்டு ஐம்பத்தொன்பது
    அறுபது அறுபத்தொன்று அறுபத்திரண்டு அறுபத்திமூன்று அறுபத்திநான்கு அறுபத்தைந்து அறுபத்தாறு அறுபத்தேழு அறுபத்தெட்டு அறுபத்தொன்பது
    எழுபது எழுபத்தொன்று எழுபத்திரண்டு எழுபத்திமூன்று எழுபத்திநான்கு எழுபத்தைந்து எழுபத்தாறு எழுபத்தேழு எழுபத்தெட்டு எழுபத்தொன்பது
    எண்பது எண்பத்தொன்று எண்பத்திரண்டு எண்பத்திமூன்று எண்பத்திநான்கு எண்பத்தைந்து எண்பத்தாறு எண்பத்தேழு எண்பத்தெட்டு எண்பத்தொன்பது
    தொண்ணூறு
""".split()
NUMBERS += [f"தொண்ணூற்று {one}" for one in NUMBERS[1:10]]
HUNDREDS = [
    "",
    *"""
    நூறு இருநூறு முன்னூறு நானூறு ஐநூறு அறுநூறு எழுநூறு எண்நூறு தொள்ளாயிரம்
""".split(),
]
# The form used when tens or ones follow.
JOINED_HUNDREDS = [
    "",
    *"""
    நூற்று இருநூற்று முன்னூற்று நானூற்று ஐநூற்று அறுநூற்று எழுநூற்று எண்நூற்று தொள்ளாயிரத்து
""".split(),
]
SCALES = ["", *"ஆயிரம் லட்சம் கோடி அரபு கராபு நீல் பத்ம சங்கு".split()]
FIRST_ORDINALS = ["", *"முதல் இரண்டாவது மூன்றாவது நான்காவது ஐந்தாவது ஆறாவது".split()]

CARDINAL_LIMIT = ORDINAL_LIMIT = CURRENCY_LIMIT = 10 * 100 ** len(SCALES)

TAMIL = Speller(
    numbers=NUMBERS,
    hundreds=HUNDREDS,
    joined_hundreds=JOINED_HUNDREDS,
    one_before_scale="ஒரு",
    scales=SCALES,
    minus="மைனஸ்",
    point="புள்ளி",
    first_ordinals=FIRST_ORDINALS,
    ordinal_suffix="ஆவது",
    fraction_by_digit=True,
)


@validate_options
def to_cardinal(value: Number, /) -> str:
    """Spell a number.

    >>> to_cardinal(100_250)
    'ஒரு லட்சம் இருநூற்று ஐம்பது'
    """
    return TAMIL.cardinal(parse_cardinal(value, CARDINAL_LIMIT))


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position.

    >>> to_ordinal(100_000)
    'ஒரு லட்சம்ஆவது'
    """
    return TAMIL.ordinal(parse_ordinal(value, ORDINAL_LIMIT))


@validate_options
def to_currency(value: Number, /, *, currency: str = "INR") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(42.5)
    'நாற்பத்திரண்டு ரூபாய் ஐம்பது பைசா'
    """
    return TAMIL.money(parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT))
