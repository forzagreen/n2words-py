"""Urdu: counted in lakhs and crores, written in the Arabic script."""

from __future__ import annotations

from n2words._currencies import UR as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words.languages._south_asian import Speller, hundreds_of

NUMBERS = """
    صفر ایک دو تین چار پانچ چھ سات آٹھ نو
    دس گیارہ بارہ تیرہ چودہ پندرہ سولہ سترہ اٹھارہ انیس
    بیس اکیس بائیس تیئیس چوبیس پچیس چھبیس ستائیس اٹھائیس انتیس
    تیس اکتیس بتیس تینتیس چونتیس پینتیس چھتیس سینتیس اڑتیس انتالیس
    چالیس اکتالیس بیالیس تینتالیس چوالیس پینتالیس چھالیس سینتالیس اڑتالیس انچاس
    پچاس اکاون باون ترپن چون پچپن چھپن ستاون اٹھاون انسٹھ
    ساٹھ اکسٹھ باسٹھ ترسٹھ چونسٹھ پینسٹھ چھیاسٹھ سڑسٹھ اڑسٹھ انہتر
    ستر اکہتر بہتر تہتر چوہتر پچھتر چھہتر ستتر اٹھہتر اناسی
    اسی اکیاسی بیاسی تریاسی چوراسی پچاسی چھیاسی ستاسی اٹھاسی نواسی
    نوے اکانوے بانوے ترانوے چورانوے پچانوے چھیانوے ستانوے اٹھانوے ننانوے
""".split()
SCALES = ["", *"ہزار لاکھ کروڑ ارب کھرب نیل پدم شنکھ".split()]
FIRST_ORDINALS = ["", *"پہلا دوسرا تیسرا چوتھا پانچواں چھٹا".split()]

CARDINAL_LIMIT = ORDINAL_LIMIT = CURRENCY_LIMIT = 10 * 100 ** len(SCALES)

URDU = Speller(
    numbers=NUMBERS,
    hundreds=hundreds_of(NUMBERS, "سو"),
    scales=SCALES,
    minus="منفی",
    point="اعشاریہ",
    first_ordinals=FIRST_ORDINALS,
    ordinal_suffix="واں",
)


@validate_options
def to_cardinal(value: Number, /) -> str:
    """Spell a number.

    >>> to_cardinal(1_234_567)
    'بارہ لاکھ چونتیس ہزار پانچ سو سڑسٹھ'
    """
    return URDU.cardinal(parse_cardinal(value, CARDINAL_LIMIT, fraction_limit=CARDINAL_LIMIT))


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position.

    >>> to_ordinal(100)
    'ایک سوواں'
    """
    return URDU.ordinal(parse_ordinal(value, ORDINAL_LIMIT))


@validate_options
def to_currency(value: Number, /, *, currency: str = "PKR") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(42.5)
    'بیالیس روپے پچاس پیسے'
    """
    return URDU.money(parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT))
