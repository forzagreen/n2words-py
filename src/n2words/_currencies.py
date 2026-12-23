"""The words each language has for money.

Tables are keyed by language rather than by country, so that Australian English can quote
a price in Kenyan shillings. How the nouns inflect is grammar and stays in the language
modules; a table only holds the forms, in the order its language expects them. A noun that
never changes has a single form.
"""

from __future__ import annotations

from typing import NamedTuple, TypeAlias

from n2words._options import Gender


class Currency(NamedTuple):
    """The nouns for a currency and its subunit."""

    major: tuple[str, ...]
    minor: tuple[str, ...] = ()
    """The forms of the subunit, or () if the currency has none in everyday use."""
    major_gender: Gender = "masculine"
    """Only meaningful in languages whose numbers agree with the noun they count."""
    minor_gender: Gender = "masculine"


Currencies: TypeAlias = dict[str, Currency]

# Currencies that do not divide into 100.
_MINOR_DIGITS = {
    **dict.fromkeys(("IDR", "IRR", "JPY", "KRW", "VND"), 0),
    **dict.fromkeys(("BHD", "IQD", "JOD", "KWD", "LYD", "OMR", "TND"), 3),
}


def minor_digits(code: str) -> int:
    """Return how many decimal digits a currency uses: 0, 2 or 3.

    >>> minor_digits("EUR"), minor_digits("JPY"), minor_digits("TND")
    (2, 0, 3)
    """
    return _MINOR_DIGITS.get(code, 2)


AM: Currencies = {"ETB": Currency(("ብር",), ("ሳንቲም",))}
AM_LATN: Currencies = {"ETB": Currency(("birr",), ("santim",))}

# Arabic nouns are listed as singular, dual, plural (3-10) and the accusative singular
# used from 11 to 99. ar_sa derives the remaining case forms from these.
_AR_RIAL = ("ريال", "ريالان", "ريالات", "ريالاً")
_AR_DINAR = ("دينار", "ديناران", "دنانير", "ديناراً")
_AR_FILS = ("فلس", "فلسان", "فلوس", "فلساً")
_AR_DIRHAM = ("درهم", "درهمان", "دراهم", "درهماً")
_AR_POUND = ("جنيه", "جنيهان", "جنيهات", "جنيهاً")
_AR_LIRA = ("ليرة", "ليرتان", "ليرات", "ليرة")
_AR_PIASTRE = ("قرش", "قرشان", "قروش", "قرشاً")
_AR_CENTIME = ("سنتيم", "سنتيمان", "سنتيمات", "سنتيماً")
AR: Currencies = {
    "SAR": Currency(_AR_RIAL, ("هللة", "هللتان", "هللات", "هللة"), minor_gender="feminine"),
    "TND": Currency(_AR_DINAR, ("مليم", "مليمان", "مليمات", "مليماً")),
    "KWD": Currency(_AR_DINAR, _AR_FILS),
    "BHD": Currency(_AR_DINAR, _AR_FILS),
    "JOD": Currency(_AR_DINAR, _AR_FILS),
    "IQD": Currency(_AR_DINAR, _AR_FILS),
    "OMR": Currency(_AR_RIAL, ("بيسة", "بيستان", "بيسات", "بيسة"), minor_gender="feminine"),
    "LYD": Currency(_AR_DINAR, _AR_DIRHAM),
    "MAD": Currency(_AR_DIRHAM, _AR_CENTIME),
    "DZD": Currency(_AR_DINAR, _AR_CENTIME),
    "AED": Currency(_AR_DIRHAM, _AR_FILS),
    "QAR": Currency(_AR_RIAL, _AR_DIRHAM),
    "YER": Currency(_AR_RIAL, _AR_FILS),
    "EGP": Currency(_AR_POUND, _AR_PIASTRE),
    "SDG": Currency(_AR_POUND, _AR_PIASTRE),
    "LBP": Currency(_AR_LIRA, _AR_PIASTRE, major_gender="feminine"),
    "SYP": Currency(_AR_LIRA, _AR_PIASTRE, major_gender="feminine"),
}
AZ: Currencies = {"AZN": Currency(("manat",), ("qəpik",))}
BN: Currencies = {"BDT": Currency(("টাকা",), ("পয়সা",))}

# Slavic and Baltic nouns: singular, few, many. Each language decides which count takes which.
CS: Currencies = {
    "CZK": Currency(
        ("koruna", "koruny", "korun"), ("haléř", "haléře", "haléřů"), major_gender="feminine"
    )
}
DA: Currencies = {"DKK": Currency(("krone", "kroner"), ("øre",))}
DE: Currencies = {"EUR": Currency(("Euro",), ("Cent",))}
EL: Currencies = {"EUR": Currency(("ευρώ", "ευρώ"), ("λεπτό", "λεπτά"))}

_EN_DOLLAR = Currency(("dollar", "dollars"), ("cent", "cents"))

EN: Currencies = {
    "USD": _EN_DOLLAR,
    "CAD": _EN_DOLLAR,
    "AUD": _EN_DOLLAR,
    "NZD": _EN_DOLLAR,
    "SGD": _EN_DOLLAR,
    "GBP": Currency(("pound", "pounds"), ("penny", "pence")),
    "EUR": Currency(("euro",), ("cent", "cents")),
    "BDT": Currency(("taka",), ("paisa", "paise")),
    "GHS": Currency(("cedi", "cedis"), ("pesewa", "pesewas")),
    "INR": Currency(("rupee", "rupees"), ("paisa", "paise")),
    "KES": Currency(("shilling", "shillings"), ("cent", "cents")),
    "MYR": Currency(("ringgit",), ("sen",)),
    "NGN": Currency(("naira",), ("kobo",)),
    "PHP": Currency(("peso", "pesos"), ("centavo", "centavos")),
    "PKR": Currency(("rupee", "rupees"), ("paisa", "paise")),
    "ZAR": Currency(("rand",), ("cent", "cents")),
    "TND": Currency(("dinar", "dinars"), ("millime", "millimes")),
    "KWD": Currency(("dinar", "dinars"), ("fils", "fils")),
    "BHD": Currency(("dinar", "dinars"), ("fils", "fils")),
    "JOD": Currency(("dinar", "dinars"), ("fils", "fils")),
    "IQD": Currency(("dinar", "dinars"), ("fils", "fils")),
    "OMR": Currency(("rial", "rials"), ("baisa", "baisas")),
    "LYD": Currency(("dinar", "dinars"), ("dirham", "dirhams")),
    "MAD": Currency(("dirham", "dirhams"), ("centime", "centimes")),
}
ES: Currencies = {
    "EUR": Currency(("euro", "euros"), ("céntimo", "céntimos")),
    "MXN": Currency(("peso", "pesos"), ("centavo", "centavos")),
    "USD": Currency(("dólar", "dólares"), ("centavo", "centavos")),
}
EU: Currencies = {"EUR": Currency(("euro",), ("zentimo",))}
FA: Currencies = {"IRR": Currency(("ریال",))}
FI: Currencies = {"EUR": Currency(("euro", "euroa"), ("sentti", "senttiä"))}
FIL: Currencies = {"PHP": Currency(("piso",), ("sentimo",))}
FR: Currencies = {
    "EUR": Currency(("euro", "euros"), ("centime", "centimes")),
    "TND": Currency(("dinar", "dinars"), ("millime", "millimes")),
    "MAD": Currency(("dirham", "dirhams"), ("centime", "centimes")),
}
GU: Currencies = {"INR": Currency(("રૂપિયો", "રૂપિયા"), ("પૈસો", "પૈસા"))}
HA: Currencies = {"NGN": Currency(("naira",), ("kobo",))}
HBO: Currencies = {"ILS": Currency(("שקל", "שקלים"), ("גרה", "גרות"))}
HE: Currencies = {"ILS": Currency(("שקל", "שקלים"), ("אגורה", "אגורות"))}
HI: Currencies = {"INR": Currency(("रुपया", "रुपये"), ("पैसा", "पैसे"))}
HR: Currencies = {"EUR": Currency(("euro", "eura", "eura"), ("cent", "centa", "centi"))}
HU: Currencies = {"HUF": Currency(("forint",), ("fillér",))}
ID: Currencies = {"IDR": Currency(("rupiah",))}
IT: Currencies = {"EUR": Currency(("euro",), ("centesimo", "centesimi"))}
JA: Currencies = {"JPY": Currency(("円",))}
KA: Currencies = {"GEL": Currency(("ლარი",), ("თეთრი",))}
KN: Currencies = {"INR": Currency(("ರೂಪಾಯಿ", "ರೂಪಾಯಿಗಳು"), ("ಪೈಸೆ", "ಪೈಸೆಗಳು"))}
KO: Currencies = {"KRW": Currency(("원",))}
LT: Currencies = {"EUR": Currency(("euras", "eurai", "eurų"), ("centas", "centai", "centų"))}
LV: Currencies = {"EUR": Currency(("eiro",), ("cents", "centi", "centu"))}
MR: Currencies = {"INR": Currency(("रुपया", "रुपये"), ("पैसा", "पैसे"))}
MS: Currencies = {"MYR": Currency(("ringgit",), ("sen",))}
NB: Currencies = {"NOK": Currency(("krone", "kroner"), ("øre",))}
NL: Currencies = {"EUR": Currency(("euro",), ("cent",))}
PA: Currencies = {"INR": Currency(("ਰੁਪਇਆ", "ਰੁਪਏ"), ("ਪੈਸਾ", "ਪੈਸੇ"))}
PL: Currencies = {"PLN": Currency(("złoty", "złote", "złotych"), ("grosz", "grosze", "groszy"))}

# Brazil and Portugal name the same euro subunit differently, so they do not share a table.
PT_BR: Currencies = {
    "BRL": Currency(("real", "reais"), ("centavo", "centavos")),
    "USD": Currency(("dólar", "dólares"), ("centavo", "centavos")),
    "EUR": Currency(("euro", "euros"), ("centavo", "centavos")),
    "GBP": Currency(("libra", "libras"), ("pêni", "pence")),
    "JPY": Currency(("iene", "ienes")),
}
PT_PT: Currencies = {"EUR": Currency(("euro", "euros"), ("cêntimo", "cêntimos"))}
RO: Currencies = {
    "MDL": Currency(("leu", "lei"), ("ban", "bani")),
    "RON": Currency(("leu", "lei"), ("ban", "bani")),
}
RU: Currencies = {
    "RUB": Currency(
        ("рубль", "рубля", "рублей"), ("копейка", "копейки", "копеек"), minor_gender="feminine"
    )
}
SR_CYRL: Currencies = {
    "RSD": Currency(
        ("динар", "динара", "динара"), ("пара", "паре", "пара"), minor_gender="feminine"
    )
}
SR_LATN: Currencies = {
    "RSD": Currency(
        ("dinar", "dinara", "dinara"), ("para", "pare", "para"), minor_gender="feminine"
    )
}
SV: Currencies = {"SEK": Currency(("krona", "kronor"), ("öre",))}
SW: Currencies = {"KES": Currency(("shilingi",), ("senti",))}
TA: Currencies = {"INR": Currency(("ரூபாய்",), ("பைசா",))}
TE: Currencies = {"INR": Currency(("రూపాయి", "రూపాయలు"), ("పైసా", "పైసలు"))}
TH: Currencies = {"THB": Currency(("บาท",), ("สตางค์",))}
TR: Currencies = {"TRY": Currency(("lira",), ("kuruş",))}
UK: Currencies = {
    "UAH": Currency(
        ("гривня", "гривні", "гривень"),
        ("копійка", "копійки", "копійок"),
        major_gender="feminine",
        minor_gender="feminine",
    )
}
UR: Currencies = {"PKR": Currency(("روپیہ", "روپے"), ("پیسہ", "پیسے"))}
VI: Currencies = {"VND": Currency(("đồng",))}
YO: Currencies = {"NGN": Currency(("náírà",), ("kọ́bọ̀",))}

# Chinese: the formal and everyday word for the unit, then the tenth and the hundredth.
ZH_HANS: Currencies = {"CNY": Currency(("圆", "元"), ("角", "分"))}
ZH_HANT: Currencies = {"TWD": Currency(("圓", "元"), ("角", "分"))}
