"""Convert numbers to words in 51 languages.

>>> import n2words
>>> n2words.to_cardinal(42)
'forty-two'
>>> n2words.to_ordinal(42, "fr")
'quarante-deuxième'
>>> n2words.to_currency("42.50", "en-GB")
'forty-two pounds and fifty pence'

To convert many numbers, look the language up once:

>>> spanish = n2words.get_language("es")
>>> [spanish.to_cardinal(n) for n in (1, 2, 3)]
['uno', 'dos', 'tres']
"""

from __future__ import annotations

from n2words._options import Option
from n2words._parsing import Number
from n2words._registry import Form, Language, available_languages, get_language

__all__ = [
    "Form",
    "Language",
    "Number",
    "Option",
    "available_languages",
    "get_language",
    "to_cardinal",
    "to_currency",
    "to_ordinal",
]


def to_cardinal(value: Number, /, lang: str = "en", **options: bool | str) -> str:
    """Spell a number in words.

    Args:
        value: Any finite number: an int, float or Decimal, or text such as ``"1e21"``.
            Text and Decimals are exact; a float is read the way Python prints it.
        lang: A BCP 47 tag. See :func:`available_languages`.
        **options: Options of that language, such as ``gender="feminine"``.

    Raises:
        TypeError: If value is not a number, or an option is unknown or mistyped.
        ValueError: If value is not finite, or an option is not one of its choices.
        OverflowError: If the language has no words for a number this large.
        LookupError: If the language is unknown.

    >>> to_cardinal(-3.14)
    'minus three point fourteen'
    >>> to_cardinal(1, "es", gender="feminine")
    'una'
    """
    return get_language(lang).to_cardinal(value, **options)


def to_ordinal(value: Number, /, lang: str = "en", **options: bool | str) -> str:
    """Spell a position in words.

    Takes the same arguments as :func:`to_cardinal` and raises the same errors, but the
    value must be a positive whole number.

    >>> to_ordinal(21)
    'twenty-first'
    >>> to_ordinal(21, "de")
    'einundzwanzigste'
    """
    return get_language(lang).to_ordinal(value, **options)


def to_currency(value: Number, /, lang: str = "en", **options: bool | str) -> str:
    """Spell an amount of money in words.

    Takes the same arguments as :func:`to_cardinal` and raises the same errors. A regional
    tag such as ``"en-US"`` implies a currency; a bare one such as ``"en"`` does not, and
    needs ``currency=``. Digits finer than the subunit are dropped, not rounded.

    Raises:
        TypeError: If the tag has no default currency and none was given.
        ValueError: If the language cannot name the currency, or the currency has no
            subunit and the amount has a fraction.

    >>> to_currency(1.5, "en-US")
    'one dollar and fifty cents'
    >>> to_currency(1.5, currency="EUR")
    'one euro and fifty cents'
    """
    return get_language(lang).to_currency(value, **options)
