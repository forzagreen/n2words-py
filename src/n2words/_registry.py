"""Which languages exist, what they are called, and how a tag resolves to one."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field, replace
from difflib import get_close_matches
from functools import cache
from importlib import import_module
from typing import Literal, NamedTuple, Protocol, TypeAlias, cast

from n2words._currencies import Currencies
from n2words._options import Option, options_of
from n2words._parsing import Number

Form: TypeAlias = Literal["cardinal", "ordinal", "currency"]
FORMS: tuple[Form, ...] = ("cardinal", "ordinal", "currency")


class _LanguageModule(Protocol):
    """What every module in n2words.languages provides."""

    CARDINAL_LIMIT: int | None
    ORDINAL_LIMIT: int | None
    CURRENCY_LIMIT: int | None
    CURRENCIES: Currencies
    to_cardinal: Callable[..., str]
    to_ordinal: Callable[..., str]
    to_currency: Callable[..., str]


class _Locale(NamedTuple):
    """A regional tag. One without a base has a module of its own."""

    name: str
    base: str | None = None
    """The locale whose words this one uses, when only the default currency differs."""
    currency: str | None = None


class _BareTag(NamedTuple):
    """A tag without a region, and the regional tag that speaks for it."""

    name: str
    default: str


_LOCALES = {
    "am-ET": _Locale("Amharic (Ethiopia)"),
    "am-Latn-ET": _Locale("Amharic (Latin, Ethiopia)"),
    "ar-SA": _Locale("Arabic (Saudi Arabia)"),
    "az-AZ": _Locale("Azerbaijani (Azerbaijan)"),
    "bn-BD": _Locale("Bangla (Bangladesh)"),
    "cs-CZ": _Locale("Czech (Czechia)"),
    "da-DK": _Locale("Danish (Denmark)"),
    "de-DE": _Locale("German (Germany)"),
    "el-GR": _Locale("Greek (Greece)"),
    "en-AU": _Locale("Australian English", "en-GB", "AUD"),
    "en-BD": _Locale("English (Bangladesh)", "en-IN", "BDT"),
    "en-CA": _Locale("Canadian English"),
    "en-GB": _Locale("British English"),
    "en-GH": _Locale("English (Ghana)", "en-GB", "GHS"),
    "en-IE": _Locale("English (Ireland)", "en-GB", "EUR"),
    "en-IN": _Locale("English (India)"),
    "en-KE": _Locale("English (Kenya)", "en-GB", "KES"),
    "en-MY": _Locale("English (Malaysia)", "en-GB", "MYR"),
    "en-NG": _Locale("English (Nigeria)", "en-GB", "NGN"),
    "en-NZ": _Locale("English (New Zealand)", "en-GB", "NZD"),
    "en-PH": _Locale("English (Philippines)", "en-GB", "PHP"),
    "en-PK": _Locale("English (Pakistan)", "en-IN", "PKR"),
    "en-SG": _Locale("English (Singapore)", "en-GB", "SGD"),
    "en-US": _Locale("American English"),
    "en-ZA": _Locale("English (South Africa)", "en-GB", "ZAR"),
    "es-ES": _Locale("European Spanish"),
    "es-MX": _Locale("Mexican Spanish", "es-ES", "MXN"),
    "es-US": _Locale("Spanish (United States)"),
    "eu-ES": _Locale("Basque (Spain)"),
    "fa-IR": _Locale("Persian (Iran)"),
    "fi-FI": _Locale("Finnish (Finland)"),
    "fil-PH": _Locale("Filipino (Philippines)"),
    "fr-BE": _Locale("French (Belgium)"),
    "fr-FR": _Locale("French (France)"),
    "gu-IN": _Locale("Gujarati (India)"),
    "ha-NG": _Locale("Hausa (Nigeria)"),
    "hbo-IL": _Locale("Biblical Hebrew (Israel)"),
    "he-IL": _Locale("Hebrew (Israel)"),
    "hi-IN": _Locale("Hindi (India)"),
    "hr-HR": _Locale("Croatian (Croatia)"),
    "hu-HU": _Locale("Hungarian (Hungary)"),
    "id-ID": _Locale("Indonesian (Indonesia)"),
    "it-IT": _Locale("Italian (Italy)"),
    "ja-JP": _Locale("Japanese (Japan)"),
    "ka-GE": _Locale("Georgian (Georgia)"),
    "kn-IN": _Locale("Kannada (India)"),
    "ko-KR": _Locale("Korean (South Korea)"),
    "lt-LT": _Locale("Lithuanian (Lithuania)"),
    "lv-LV": _Locale("Latvian (Latvia)"),
    "mr-IN": _Locale("Marathi (India)"),
    "ms-MY": _Locale("Malay (Malaysia)"),
    "nb-NO": _Locale("Norwegian Bokmål (Norway)"),
    "nl-NL": _Locale("Dutch (Netherlands)"),
    "pa-IN": _Locale("Punjabi (India)"),
    "pl-PL": _Locale("Polish (Poland)"),
    "pt-BR": _Locale("Brazilian Portuguese"),
    "pt-PT": _Locale("European Portuguese"),
    "ro-MD": _Locale("Romanian (Moldova)", "ro-RO", "MDL"),
    "ro-RO": _Locale("Romanian (Romania)"),
    "ru-RU": _Locale("Russian (Russia)"),
    "sr-Cyrl-RS": _Locale("Serbian (Cyrillic, Serbia)"),
    "sr-Latn-RS": _Locale("Serbian (Latin, Serbia)"),
    "sv-SE": _Locale("Swedish (Sweden)"),
    "sw-KE": _Locale("Swahili (Kenya)"),
    "ta-IN": _Locale("Tamil (India)"),
    "te-IN": _Locale("Telugu (India)"),
    "th-TH": _Locale("Thai (Thailand)"),
    "tr-TR": _Locale("Turkish (Türkiye)"),
    "uk-UA": _Locale("Ukrainian (Ukraine)"),
    "ur-PK": _Locale("Urdu (Pakistan)"),
    "vi-VN": _Locale("Vietnamese (Vietnam)"),
    "yo-NG": _Locale("Yoruba (Nigeria)"),
    "zh-Hans-CN": _Locale("Chinese (Simplified, China)"),
    "zh-Hant-TW": _Locale("Chinese (Traditional, Taiwan)"),
}

# Amharic, Portuguese, Serbian and Chinese are left out on purpose: their variants differ
# in script or grammar, so picking one for the caller would be a guess.
_BARE_TAGS = {
    "ar": _BareTag("Arabic", "ar-SA"),
    "az": _BareTag("Azerbaijani", "az-AZ"),
    "bn": _BareTag("Bangla", "bn-BD"),
    "cs": _BareTag("Czech", "cs-CZ"),
    "da": _BareTag("Danish", "da-DK"),
    "de": _BareTag("German", "de-DE"),
    "el": _BareTag("Greek", "el-GR"),
    "en": _BareTag("English", "en-US"),
    "es": _BareTag("Spanish", "es-ES"),
    "eu": _BareTag("Basque", "eu-ES"),
    "fa": _BareTag("Persian", "fa-IR"),
    "fi": _BareTag("Finnish", "fi-FI"),
    "fil": _BareTag("Filipino", "fil-PH"),
    "fr": _BareTag("French", "fr-FR"),
    "gu": _BareTag("Gujarati", "gu-IN"),
    "ha": _BareTag("Hausa", "ha-NG"),
    "hbo": _BareTag("Biblical Hebrew", "hbo-IL"),
    "he": _BareTag("Hebrew", "he-IL"),
    "hi": _BareTag("Hindi", "hi-IN"),
    "hr": _BareTag("Croatian", "hr-HR"),
    "hu": _BareTag("Hungarian", "hu-HU"),
    "id": _BareTag("Indonesian", "id-ID"),
    "it": _BareTag("Italian", "it-IT"),
    "ja": _BareTag("Japanese", "ja-JP"),
    "ka": _BareTag("Georgian", "ka-GE"),
    "kn": _BareTag("Kannada", "kn-IN"),
    "ko": _BareTag("Korean", "ko-KR"),
    "lt": _BareTag("Lithuanian", "lt-LT"),
    "lv": _BareTag("Latvian", "lv-LV"),
    "mr": _BareTag("Marathi", "mr-IN"),
    "ms": _BareTag("Malay", "ms-MY"),
    "nb": _BareTag("Norwegian Bokmål", "nb-NO"),
    "nl": _BareTag("Dutch", "nl-NL"),
    "pa": _BareTag("Punjabi", "pa-IN"),
    "pl": _BareTag("Polish", "pl-PL"),
    "ro": _BareTag("Romanian", "ro-RO"),
    "ru": _BareTag("Russian", "ru-RU"),
    "sv": _BareTag("Swedish", "sv-SE"),
    "sw": _BareTag("Swahili", "sw-KE"),
    "ta": _BareTag("Tamil", "ta-IN"),
    "te": _BareTag("Telugu", "te-IN"),
    "th": _BareTag("Thai", "th-TH"),
    "tr": _BareTag("Turkish", "tr-TR"),
    "uk": _BareTag("Ukrainian", "uk-UA"),
    "ur": _BareTag("Urdu", "ur-PK"),
    "vi": _BareTag("Vietnamese", "vi-VN"),
    "yo": _BareTag("Yoruba", "yo-NG"),
}

_TAGS = {tag.lower(): tag for tag in (*_LOCALES, *_BARE_TAGS)}


@dataclass(frozen=True, slots=True)
class Language:
    """A language, ready to spell numbers. Get one from :func:`get_language`.

    >>> from n2words import get_language
    >>> french = get_language("fr")
    >>> french.to_cardinal(71), french.to_ordinal(71)
    ('soixante et onze', 'soixante et onzième')
    """

    tag: str
    """The BCP 47 tag, such as ``"en-GB"`` or ``"en"``."""
    name: str
    """The English name, such as ``"British English"``."""
    locale: str
    """The regional tag whose words are used: ``"en-US"`` for ``"en"``."""
    default_currency: str | None
    """The currency used when none is given, or None if the tag names no country."""
    _module: _LanguageModule = field(repr=False, compare=False)

    def to_cardinal(self, value: Number, /, **options: bool | str) -> str:
        """Spell a number: 42 is "forty-two". See :func:`n2words.to_cardinal`."""
        return self._module.to_cardinal(value, **options)

    def to_ordinal(self, value: Number, /, **options: bool | str) -> str:
        """Spell a position: 42 is "forty-second". See :func:`n2words.to_ordinal`."""
        return self._module.to_ordinal(value, **options)

    def to_currency(self, value: Number, /, **options: bool | str) -> str:
        """Spell an amount of money. See :func:`n2words.to_currency`."""
        if "currency" not in options:
            if self.default_currency is None:
                raise TypeError(
                    f"{self.tag!r} names a language, not a country, so it has no default "
                    f"currency: pass currency=... or use a regional tag such as {self.locale!r}"
                )
            options["currency"] = self.default_currency
        return self._module.to_currency(value, **options)

    @property
    def currencies(self) -> tuple[str, ...]:
        """The ISO 4217 codes of the currencies this language can name."""
        return tuple(self._module.CURRENCIES)

    def limit(self, form: Form) -> int | None:
        """Return the first number a form has no words for, or None if there is none."""
        limits = {
            "cardinal": self._module.CARDINAL_LIMIT,
            "ordinal": self._module.ORDINAL_LIMIT,
            "currency": self._module.CURRENCY_LIMIT,
        }
        return limits[form]

    def options(self, form: Form) -> Mapping[str, Option]:
        """Return the keyword options a form accepts, by name."""
        if form != "currency":
            return options_of(getattr(self._module, f"to_{form}"))
        options = options_of(self._module.to_currency)
        currency = replace(
            options["currency"], default=self.default_currency, choices=self.currencies
        )
        return {**options, "currency": currency}


def available_languages() -> tuple[str, ...]:
    """Return every supported tag, sorted.

    >>> available_languages()[:5]
    ('am-ET', 'am-Latn-ET', 'ar', 'ar-SA', 'az')
    """
    return tuple(sorted(_TAGS.values()))


def get_language(tag: str) -> Language:
    """Look up a language by its BCP 47 tag.

    Case does not matter, and underscores work too, so locale names such as ``en_US`` can
    be passed as they are.

    Raises:
        LookupError: If the tag is unknown, or names a language whose variants differ too
            much to choose one.

    >>> get_language("pt_br").name
    'Brazilian Portuguese'
    """
    key = tag.replace("_", "-").lower()
    if key not in _TAGS:
        raise LookupError(f"unknown language: {tag!r}{_suggest(key)}")
    return _load(_TAGS[key])


@cache
def _load(tag: str) -> Language:
    if tag in _BARE_TAGS:
        name, tag_locale = _BARE_TAGS[tag]
        return Language(tag, name, tag_locale, None, _import(tag_locale))
    name, base, currency = _LOCALES[tag]
    module = _import(base or tag)
    if currency is None:
        currency = cast("str", options_of(module.to_currency)["currency"].default)
    return Language(tag, name, base or tag, currency, module)


def _import(locale: str) -> _LanguageModule:
    name = locale.lower().replace("-", "_")
    return cast("_LanguageModule", import_module(f"n2words.languages.{name}"))


def _suggest(key: str) -> str:
    """Point an unknown tag at its own family, or failing that at similar tags."""
    primary = key.partition("-")[0]
    tags = [tag for low, tag in _TAGS.items() if low.partition("-")[0] == primary]
    tags = tags or [_TAGS[low] for low in get_close_matches(key, _TAGS)]
    return f"; try {', '.join(sorted(tags))}" if tags else ""
