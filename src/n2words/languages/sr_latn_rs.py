"""Serbian in the Latin script: counts in "hiljada", "dve hiljade"."""

from __future__ import annotations

from n2words._currencies import SR_LATN as CURRENCIES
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
    units={"masculine": _MASCULINE, "feminine": ["", "jedna", "dve", *_MASCULINE[3:]]},
    tens="""
    _ _ dvadeset trideset četrdeset pedeset šezdeset sedamdeset osamdeset devedeset
    """.split(),
    hundreds=["", *"sto dvesta trista četiristo petsto šesto sedamsto osamsto devetsto".split()],
    scales=[
        scale.split()
        for scale in (
            "",
            "hiljada hiljade hiljada",
            "milion miliona miliona",
            "milijarda milijarde milijarda",
            "bilion biliona biliona",
            "bilijarda bilijarde bilijarda",
            "trilion triliona triliona",
            "trilijarda trilijarde trilijarda",
            "kvadrilion kvadriliona kvadriliona",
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
    _ stoti dvestoti tristoti četiristoti petstoti šestoti sedamstoti osamstoti devetstoti
    """.split(),
    ordinal_scales=[
        "",
        *"""
    hiljaditi milioniti milijarditi bilioniti bilijarditi
    trilioniti trilijarditi kvadrilioniti kvadrilijarditi
        """.split(),
    ],
    zero="nula",
    minus="minus",
    point="zapeta",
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
    'dve hiljade dva'
    >>> to_cardinal(2, gender="feminine")
    'dve'
    """
    number = parse_cardinal(value, CARDINAL_LIMIT, fraction_limit=CARDINAL_LIMIT)
    return serbocroatian.cardinal(number, gender, _WORDS)


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position, in the masculine.

    >>> to_ordinal(2023)
    'dve hiljade dvadeset treći'
    """
    return serbocroatian.ordinal(parse_ordinal(value, ORDINAL_LIMIT), _WORDS)


@validate_options
def to_currency(value: Number, /, *, and_: bool = True, currency: str = "RSD") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        and_: Say "i" between the units and the subunits.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(21.02)
    'dvadeset jedan dinar i dve pare'
    """
    amount = parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT)
    return serbocroatian.money(amount, _WORDS, "i" if and_ else "")
