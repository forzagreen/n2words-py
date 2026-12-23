"""Gujarati: counted in lakhs and crores, with decimals read digit by digit."""

from __future__ import annotations

from n2words._currencies import GU as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words.languages._south_asian import Speller, hundreds_of

NUMBERS = """
    શૂન્ય એક બે ત્રણ ચાર પાંચ છ સાત આઠ નવ
    દસ અગિયાર બાર તેર ચૌદ પંદર સોળ સત્તર અઢાર ઓગણીસ
    વીસ એકવીસ બાવીસ ત્રેવીસ ચોવીસ પચીસ છવ્વીસ સત્તાવીસ અઠ્ઠાવીસ ઓગણત્રીસ
    ત્રીસ એકત્રીસ બત્રીસ તેત્રીસ ચોત્રીસ પાંત્રીસ છત્રીસ સાડત્રીસ અડત્રીસ ઓગણચાલીસ
    ચાલીસ એકતાલીસ બેતાળીસ ત્રેતાળીસ ચુંમાલીસ પિસ્તાલીસ છેતાળીસ સુડતાળીસ અડતાળીસ ઓગણપચાસ
    પચાસ એકાવન બાવન ત્રેપન ચોપન પંચાવન છપ્પન સત્તાવન અઠ્ઠાવન ઓગણસાઠ
    સાઠ એકસઠ બાસઠ ત્રેસઠ ચોસઠ પાંસઠ છાસઠ સડસઠ અડસઠ અગણોસિત્તેર
    સિત્તેર એકોતેર બોતેર તોતેર ચુમોતેર પંચોતેર છોતેર સિત્યોતેર ઇઠ્યોતેર ઓગણાએંસી
    એંસી એક્યાસી બ્યાસી ત્યાસી ચોર્યાસી પંચાસી છ્યાસી સિત્યાસી અઠ્યાસી નેવ્યાસી
    નેવું એકાણું બાણું ત્રાણું ચોરાણું પંચાણું છન્નું સત્તાણું અઠ્ઠાણું નવ્વાણું
""".split()
SCALES = ["", *"હજાર લાખ કરોડ અબજ ખરબ નીલ પદ્મ શંખ".split()]
FIRST_ORDINALS = ["", *"પહેલું બીજું ત્રીજું ચોથું પાંચમું છઠ્ઠું".split()]

CARDINAL_LIMIT = ORDINAL_LIMIT = CURRENCY_LIMIT = 10 * 100 ** len(SCALES)

GUJARATI = Speller(
    numbers=NUMBERS,
    hundreds=hundreds_of(NUMBERS, "સો"),
    scales=SCALES,
    minus="ઋણ",
    point="દશાંશ",
    first_ordinals=FIRST_ORDINALS,
    ordinal_suffix="મું",
    fraction_by_digit=True,
)


@validate_options
def to_cardinal(value: Number, /) -> str:
    """Spell a number.

    >>> to_cardinal(3.14)
    'ત્રણ દશાંશ એક ચાર'
    """
    return GUJARATI.cardinal(parse_cardinal(value, CARDINAL_LIMIT))


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position.

    >>> to_ordinal(6)
    'છઠ્ઠું'
    """
    return GUJARATI.ordinal(parse_ordinal(value, ORDINAL_LIMIT))


@validate_options
def to_currency(value: Number, /, *, currency: str = "INR") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(1.01)
    'એક રૂપિયો એક પૈસો'
    """
    return GUJARATI.money(parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT))
