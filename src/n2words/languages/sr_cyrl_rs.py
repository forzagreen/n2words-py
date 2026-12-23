"""Serbian in the Cyrillic script: counts in "хиљада", "две хиљаде"."""

from __future__ import annotations

from n2words._currencies import SR_CYRL as CURRENCIES
from n2words._options import Gender, validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words.languages import _serbocroatian as serbocroatian

_MASCULINE = [
    "",
    *"""
    један два три четири пет шест седам осам девет
    десет једанаест дванаест тринаест четрнаест
    петнаест шеснаест седамнаест осамнаест деветнаест
    """.split(),
]

_WORDS = serbocroatian.Vocabulary(
    units={"masculine": _MASCULINE, "feminine": ["", "једна", "две", *_MASCULINE[3:]]},
    tens="""
    _ _ двадесет тридесет четрдесет педесет шездесет седамдесет осамдесет деведесет
    """.split(),
    hundreds=["", *"сто двеста триста четиристо петсто шесто седамсто осамсто деветсто".split()],
    scales=[
        scale.split()
        for scale in (
            "",
            "хиљада хиљаде хиљада",
            "милион милиона милиона",
            "милијарда милијарде милијарда",
            "билион билиона билиона",
            "билијарда билијарде билијарда",
            "трилион трилиона трилиона",
            "трилијарда трилијарде трилијарда",
            "квадрилион квадрилиона квадрилиона",
            "квадрилијарда квадрилијарде квадрилијарда",
        )
    ],
    ordinal_units="""
    _ први други трећи четврти пети шести седми осми девети
    десети једанаести дванаести тринаести четрнаести
    петнаести шеснаести седамнаести осамнаести деветнаести
    """.split(),
    ordinal_tens="""
    _ _ двадесети тридесети четрдесети педесети шездесети седамдесети осамдесети деведесети
    """.split(),
    ordinal_hundreds="""
    _ стоти двестоти тристоти четиристоти петстоти шестоти седамстоти осамстоти деветстоти
    """.split(),
    ordinal_scales=[
        "",
        *"""
    хиљадити милионити милијардити билионити билијардити
    трилионити трилијардити квадрилионити квадрилијардити
        """.split(),
    ],
    zero="нула",
    minus="минус",
    point="запета",
)

CARDINAL_LIMIT = CURRENCY_LIMIT = 1000 ** len(_WORDS.scales)
ORDINAL_LIMIT = 1000 ** len(_WORDS.ordinal_scales)


@validate_options
def to_cardinal(value: Number, /, *, gender: Gender = "masculine") -> str:
    """Spell a number.

    Args:
        value: The number to spell.
        gender: The gender of the noun being counted, which changes one and two.

    >>> to_cardinal(2002)
    'две хиљаде два'
    >>> to_cardinal(2, gender="feminine")
    'две'
    """
    number = parse_cardinal(value, CARDINAL_LIMIT, fraction_limit=CARDINAL_LIMIT)
    return serbocroatian.cardinal(number, gender, _WORDS)


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position, in the masculine.

    >>> to_ordinal(2023)
    'две хиљаде двадесет трећи'
    """
    return serbocroatian.ordinal(parse_ordinal(value, ORDINAL_LIMIT), _WORDS)


@validate_options
def to_currency(value: Number, /, *, and_: bool = True, currency: str = "RSD") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        and_: Say "и" between the units and the subunits.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(21.02)
    'двадесет један динар и две паре'
    """
    amount = parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT)
    return serbocroatian.money(amount, _WORDS, "и" if and_ else "")
