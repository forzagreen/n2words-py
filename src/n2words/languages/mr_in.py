"""Marathi: counted in lakhs and crores, with decimals read digit by digit."""

from __future__ import annotations

from n2words._currencies import MR as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words.languages._south_asian import Speller, hundreds_of

NUMBERS = """
    शून्य एक दोन तीन चार पाच सहा सात आठ नऊ
    दहा अकरा बारा तेरा चौदा पंधरा सोळा सतरा अठरा एकोणीस
    वीस एकवीस बावीस तेवीस चोवीस पंचवीस सव्वीस सत्तावीस अठ्ठावीस एकोणतीस
    तीस एकतीस बत्तीस तेहेतीस चौतीस पस्तीस छत्तीस सदतीस अडतीस एकोणचाळीस
    चाळीस एकेचाळीस बेचाळीस त्रेचाळीस चव्वेचाळीस पंचेचाळीस सेहेचाळीस सत्तेचाळीस अठ्ठेचाळीस एकोणपन्नास
    पन्नास एक्काव्वन बावन्न त्रेपन्न चोपन्न पंचाव्वन छप्पन्न सत्तावन्न अठ्ठावन्न एकोणसाठ
    साठ एकसष्ठ बासष्ठ त्रेसष्ठ चौसष्ठ पासष्ठ सहासष्ठ सदुसष्ठ अडुसष्ठ एकोणसत्तर
    सत्तर एकाहत्तर बाहत्तर त्र्याहत्तर चौऱ्याहत्तर पंच्याहत्तर शहात्तर सत्याहत्तर अठ्ठ्याहत्तर एकोणऐंशी
    ऐंशी एक्याऐंशी ब्याऐंशी त्र्याऐंशी चौऱ्याऐंशी पंच्याऐंशी शहाऐंशी सत्याऐंशी अठ्ठ्याऐंशी एकोणनव्वद
    नव्वद एक्याण्णव ब्याण्णव त्र्याण्णव चौऱ्याण्णव पंच्याण्णव शहाण्णव सत्याण्णव अठ्ठ्याण्णव नव्याण्णव
""".split()
SCALES = ["", *"हजार लाख कोटी अब्ज खर्व निखर्व महापद्म शंकू".split()]
FIRST_ORDINALS = ["", *"पहिला दुसरा तिसरा चौथा पाचवा सहावा".split()]

CARDINAL_LIMIT = ORDINAL_LIMIT = CURRENCY_LIMIT = 10 * 100 ** len(SCALES)

MARATHI = Speller(
    numbers=NUMBERS,
    hundreds=hundreds_of(NUMBERS, "शंभर"),
    scales=SCALES,
    minus="उणे",
    point="दशांश",
    first_ordinals=FIRST_ORDINALS,
    ordinal_suffix="वा",
    fraction_by_digit=True,
)


@validate_options
def to_cardinal(value: Number, /) -> str:
    """Spell a number.

    >>> to_cardinal(3.05)
    'तीन दशांश शून्य पाच'
    """
    return MARATHI.cardinal(parse_cardinal(value, CARDINAL_LIMIT))


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position.

    >>> to_ordinal(3)
    'तिसरा'
    """
    return MARATHI.ordinal(parse_ordinal(value, ORDINAL_LIMIT))


@validate_options
def to_currency(value: Number, /, *, currency: str = "INR") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(42.5)
    'बेचाळीस रुपये पन्नास पैसे'
    """
    return MARATHI.money(parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT))
