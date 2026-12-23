"""Hindi: a word of its own for every number to 99, counted in lakhs and crores."""

from __future__ import annotations

from n2words._currencies import HI as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words.languages._south_asian import Speller, hundreds_of

NUMBERS = """
    शून्य एक दो तीन चार पाँच छह सात आठ नौ
    दस ग्यारह बारह तेरह चौदह पंद्रह सोलह सत्रह अठारह उन्नीस
    बीस इक्कीस बाईस तेईस चौबीस पच्चीस छब्बीस सत्ताईस अट्ठाईस उनतीस
    तीस इकतीस बत्तीस तैंतीस चौंतीस पैंतीस छत्तीस सैंतीस अड़तीस उनतालीस
    चालीस इकतालीस बयालीस तेतालीस चवालीस पैंतालीस छियालीस सैंतालीस अड़तालीस उनचास
    पचास इक्यावन बावन तिरपन चौवन पचपन छप्पन सत्तावन अट्ठावन उनसठ
    साठ इकसठ बासठ तिरसठ चौंसठ पैंसठ छियासठ सड़सठ अड़सठ उनहत्तर
    सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर पचहत्तर छिहत्तर सतहत्तर अठहत्तर उन्यासी
    अस्सी इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी अट्ठासी नवासी
    नब्बे इक्यानवे बानवे तिरानवे चौरानवे पचानवे छियानवे सत्तानवे अट्ठानवे निन्यानवे
""".split()
SCALES = ["", *"हज़ार लाख करोड़ अरब खरब नील पद्म शंख".split()]
FIRST_ORDINALS = ["", *"पहला दूसरा तीसरा चौथा पाँचवाँ छठा".split()]

CARDINAL_LIMIT = ORDINAL_LIMIT = CURRENCY_LIMIT = 10 * 100 ** len(SCALES)

HINDI = Speller(
    numbers=NUMBERS,
    hundreds=hundreds_of(NUMBERS, "सौ"),
    scales=SCALES,
    minus="माइनस",
    point="दशमलव",
    first_ordinals=FIRST_ORDINALS,
    ordinal_suffix="वाँ",
)


@validate_options
def to_cardinal(value: Number, /) -> str:
    """Spell a number.

    >>> to_cardinal(1_234_567)
    'बारह लाख चौंतीस हज़ार पाँच सौ सड़सठ'
    """
    return HINDI.cardinal(parse_cardinal(value, CARDINAL_LIMIT, fraction_limit=CARDINAL_LIMIT))


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position.

    >>> to_ordinal(100_000)
    'एक लाखवाँ'
    """
    return HINDI.ordinal(parse_ordinal(value, ORDINAL_LIMIT))


@validate_options
def to_currency(value: Number, /, *, currency: str = "INR") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(1.5)
    'एक रुपया पचास पैसे'
    """
    return HINDI.money(parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT))
