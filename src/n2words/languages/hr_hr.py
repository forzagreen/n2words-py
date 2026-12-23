"""Croatian: counts in "tisuća" and "milijun", "dvije tisuće"."""

from __future__ import annotations

from n2words._currencies import HR as CURRENCIES
from n2words._options import Gender, validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words.languages import _serbocroatian as serbocroatian

_MASCULINE = [
    "",
    *"""
    jedan dva tri četiri pet šest sedam osam devet
    deset jedanaest dvanaest trinaest četrnaest
    petnaest šesnaest sedamnaest osamnaest devetnaest
    """.split(),
]

_WORDS = serbocroatian.Vocabulary(
    units={"masculine": _MASCULINE, "feminine": ["", "jedna", "dvije", *_MASCULINE[3:]]},
    tens="""
    _ _ dvadeset trideset četrdeset pedeset šezdeset sedamdeset osamdeset devedeset
    """.split(),
    hundreds=["", *"sto dvjesto tristo četiristo petsto šesto sedamsto osamsto devetsto".split()],
    scales=[
        scale.split()
        for scale in (
            "",
            "tisuća tisuće tisuća",
            "milijun milijuna milijuna",
            "milijarda milijarde milijarda",
            "bilijun bilijuna bilijuna",
            "bilijarda bilijarde bilijarda",
            "trilijun trilijuna trilijuna",
            "trilijarda trilijarde trilijarda",
            "kvadrilijun kvadrilijuna kvadrilijuna",
            "kvadrilijarda kvadrilijarde kvadrilijarda",
        )
    ],
    ordinal_units="""
    _ prvi drugi treći četvrti peti šesti sedmi osmi deveti
    deseti jedanaesti dvanaesti trinaesti četrnaesti
    petnaesti šesnaesti sedamnaesti osamnaesti devetnaesti
    """.split(),
    ordinal_tens="""
    _ _ dvadeseti trideseti četrdeseti pedeseti šezdeseti sedamdeseti osamdeseti devedeseti
    """.split(),
    ordinal_hundreds="""
    _ stoti dvjestoti tristoti četiristoti petstoti šeststoti sedamstoti osamstoti devetstoti
    """.split(),
    ordinal_scales=["", *"tisućiti milijunti milijarditi bilijunti".split()],
    zero="nula",
    minus="minus",
    point="zarez",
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
    'dvije tisuće dva'
    >>> to_cardinal(2, gender="feminine")
    'dvije'
    """
    number = parse_cardinal(value, CARDINAL_LIMIT, fraction_limit=CARDINAL_LIMIT)
    return serbocroatian.cardinal(number, gender, _WORDS)


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position, in the masculine.

    >>> to_ordinal(2023)
    'dvije tisuće dvadeset treći'
    """
    return serbocroatian.ordinal(parse_ordinal(value, ORDINAL_LIMIT), _WORDS)


@validate_options
def to_currency(value: Number, /, *, currency: str = "EUR") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(21.02)
    'dvadeset jedan euro dva centa'
    """
    amount = parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT)
    return serbocroatian.money(amount, _WORDS)
