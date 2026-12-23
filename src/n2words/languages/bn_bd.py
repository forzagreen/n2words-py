"""Bengali as written in Bangladesh, counted in lakhs and crores."""

from __future__ import annotations

from n2words._currencies import BN as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words.languages._south_asian import Speller, hundreds_of

NUMBERS = """
    শূন্য এক দুই তিন চার পাঁচ ছয় সাত আট নয়
    দশ এগারো বারো তেরো চৌদ্দ পনেরো ষোল সতেরো আঠারো উনিশ
    বিশ একুশ বাইশ তেইশ চব্বিশ পঁচিশ ছাব্বিশ সাতাশ আঠাশ উনত্রিশ
    ত্রিশ একত্রিশ বত্রিশ তেত্রিশ চৌত্রিশ পঁয়ত্রিশ ছত্রিশ সাঁইত্রিশ আটত্রিশ উনচল্লিশ
    চল্লিশ একচল্লিশ বেয়াল্লিশ তেতাল্লিশ চুয়াল্লিশ পঁয়তাল্লিশ ছেচল্লিশ সাতচল্লিশ আটচল্লিশ উনপঞ্চাশ
    পঞ্চাশ একান্ন বাহান্ন তিপ্পান্ন চুয়ান্ন পঞ্চান্ন ছাপ্পান্ন সাতান্ন আটান্ন উনষাট
    ষাট একষট্টি বাষট্টি তেষট্টি চৌষট্টি পঁয়ষট্টি ছেষট্টি সাতষট্টি আটষট্টি ঊনসত্তর
    সত্তর একাত্তর বাহাত্তর তেহাত্তর চুয়াত্তর পঁচাত্তর ছিয়াত্তর সাতাত্তর আটাত্তর উনআশি
    আশি একাশি বিরাশি তিরাশি চুরাশি পঁচাশি ছিয়াশি সাতাশি আটাশি উননব্বই
    নব্বই একানব্বই বিরানব্বই তিরানব্বই চুরানব্বই পঁচানব্বই ছিয়ানব্বই সাতানব্বই আটানব্বই নিরানব্বই
""".split()
SCALES = ["", *"হাজার লাখ কোটি আরব খরব নীল পদ্ম শঙ্খ".split()]
FIRST_ORDINALS = ["", *"প্রথম দ্বিতীয় তৃতীয় চতুর্থ পঞ্চম ষষ্ঠ".split()]

CARDINAL_LIMIT = ORDINAL_LIMIT = CURRENCY_LIMIT = 10 * 100 ** len(SCALES)

BENGALI = Speller(
    numbers=NUMBERS,
    hundreds=hundreds_of(NUMBERS, "শত"),
    scales=SCALES,
    minus="মাইনাস",
    point="দশমিক",
    first_ordinals=FIRST_ORDINALS,
    ordinal_suffix="তম",
)


@validate_options
def to_cardinal(value: Number, /) -> str:
    """Spell a number.

    >>> to_cardinal(1_234_567)
    'বারো লাখ চৌত্রিশ হাজার পাঁচ শত সাতষট্টি'
    """
    return BENGALI.cardinal(parse_cardinal(value, CARDINAL_LIMIT, fraction_limit=CARDINAL_LIMIT))


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position.

    >>> to_ordinal(5)
    'পঞ্চম'
    """
    return BENGALI.ordinal(parse_ordinal(value, ORDINAL_LIMIT))


@validate_options
def to_currency(value: Number, /, *, currency: str = "BDT") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(42.5)
    'বেয়াল্লিশ টাকা পঞ্চাশ পয়সা'
    """
    return BENGALI.money(parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT))
