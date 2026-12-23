"""Punjabi in Gurmukhi script, counted in lakhs and crores."""

from __future__ import annotations

from n2words._currencies import PA as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words.languages._south_asian import Speller, hundreds_of

NUMBERS = """
    ਸਿਫ਼ਰ ਇੱਕ ਦੋ ਤਿੰਨ ਚਾਰ ਪੰਜ ਛੇ ਸੱਤ ਅੱਠ ਨੌਂ
    ਦੱਸ ਗਿਆਰਾਂ ਬਾਰਾਂ ਤੇਰਾਂ ਚੌਦਾਂ ਪੰਦਰਾਂ ਸੋਲਾਂ ਸਤਾਰਾਂ ਅਠਾਰਾਂ ਉੱਨੀ
    ਵੀਹ ਇੱਕੀ ਬਾਈ ਤੇਈ ਚੌਬੀ ਪੱਚੀ ਛੱਬੀ ਸਤਾਈ ਅਠਾਈ ਉਨੱਤੀ
    ਤੀਹ ਇਕੱਤੀ ਬੱਤੀ ਤੇਤੀ ਚੌਂਤੀ ਪੈਂਤੀ ਛੱਤੀ ਸੈਂਤੀ ਅਠੱਤੀ ਉਨਤਾਲੀ
    ਚਾਲੀ ਇਕਤਾਲੀ ਬਿਆਲੀ ਤਿਰਤਾਲੀ ਚੁਵਾਲੀ ਪੰਤਾਲੀ ਛਿਆਲੀ ਸੈਂਤਾਲੀ ਅਠਤਾਲੀ ਉਨੰਜਾ
    ਪੰਜਾਹ ਇਕਵੰਜਾ ਬਵੰਜਾ ਤਰਵੰਜਾ ਚੁਰਵੰਜਾ ਪੰਜਵੰਜਾ ਛਪੰਜਾ ਸੱਤਵੰਜਾ ਅਠਵੰਜਾ ਉਨਾਹਠ
    ਸੱਠ ਇਕਾਹਠ ਬਾਹਠ ਤਰਸਠ ਚੌਂਸਠ ਪੈਂਸਠ ਛਿਆਸਠ ਸੜਸਠ ਅੜਸਠ ਉਣਹੱਤਰ
    ਸਤੱਰ ਇਕਹੱਤਰ ਬਹੱਤਰ ਤਹੱਤਰ ਚੌਹੱਤਰ ਪੰਝਹੱਤਰ ਛਿਹੱਤਰ ਸਤੱਤਰ ਅਠੱਤਰ ਉਨਾਸੀ
    ਅੱਸੀ ਇਕਿਆਸੀ ਬਿਆਸੀ ਤਰਿਆਸੀ ਚੌਰਿਆਸੀ ਪਚਾਸੀ ਛਿਆਸੀ ਸੱਤਾਸੀ ਅਠਾਸੀ ਨਵਾਸੀ
    ਨੱਬੇ ਇਕਾਨਵੇਂ ਬਾਨਵੇਂ ਤਰਾਨਵੇਂ ਚੁਰਾਨਵੇਂ ਪੰਚਾਨਵੇਂ ਛਿਆਨਵੇਂ ਸਤਾਨਵੇਂ ਅਠਾਨਵੇਂ ਨਿਨਾਨਵੇਂ
""".split()
SCALES = ["", *"ਹਜ਼ਾਰ ਲੱਖ ਕਰੋੜ ਅਰਬ ਖਰਬ ਨੀਲ ਪਦਮ ਸ਼ੰਖ".split()]
FIRST_ORDINALS = ["", *"ਪਹਿਲਾ ਦੂਜਾ ਤੀਜਾ ਚੌਥਾ ਪੰਜਵਾਂ ਛੇਵਾਂ".split()]

CARDINAL_LIMIT = ORDINAL_LIMIT = CURRENCY_LIMIT = 10 * 100 ** len(SCALES)

PUNJABI = Speller(
    numbers=NUMBERS,
    hundreds=hundreds_of(NUMBERS, "ਸੌ"),
    scales=SCALES,
    minus="ਮਾਇਨਸ",
    point="ਦਸ਼ਮਲਵ",
    first_ordinals=FIRST_ORDINALS,
    ordinal_suffix="ਵਾਂ",
)


@validate_options
def to_cardinal(value: Number, /) -> str:
    """Spell a number.

    >>> to_cardinal(1_234_567)
    'ਬਾਰਾਂ ਲੱਖ ਚੌਂਤੀ ਹਜ਼ਾਰ ਪੰਜ ਸੌ ਸੜਸਠ'
    """
    return PUNJABI.cardinal(parse_cardinal(value, CARDINAL_LIMIT, fraction_limit=CARDINAL_LIMIT))


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position.

    >>> to_ordinal(2)
    'ਦੂਜਾ'
    """
    return PUNJABI.ordinal(parse_ordinal(value, ORDINAL_LIMIT))


@validate_options
def to_currency(value: Number, /, *, currency: str = "INR") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(42.5)
    'ਬਿਆਲੀ ਰੁਪਏ ਪੰਜਾਹ ਪੈਸੇ'
    """
    return PUNJABI.money(parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT))
