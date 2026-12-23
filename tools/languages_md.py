"""Write LANGUAGES.md from what the languages declare about themselves.

Usage: python tools/languages_md.py [--check]

With --check, only fail if the file is out of date.
"""

from __future__ import annotations

import sys
from pathlib import Path

from n2words import Form, Language, Option, available_languages, get_language

FORMS: tuple[Form, ...] = ("cardinal", "ordinal", "currency")
TARGET = Path(__file__).parents[1] / "LANGUAGES.md"
HEADER = """\
# Languages

<!-- Written by tools/languages_md.py. Do not edit. -->

{languages} languages in {locales} regional variants. Every one spells cardinals, ordinals and
currency.

A **short tag** names a language and stands for one of its variants. It has no default
currency, because a language is not a country. Amharic, Chinese, Portuguese and Serbian have
no short tag: their variants differ in script or grammar, so you choose.

| Tag | Short | Language | Cardinals below | Ordinals below | Currencies | Options |
| --- | --- | --- | --- | --- | --- | --- |
"""
OPTIONS = """
## Options

Pass them as keyword arguments: `to_cardinal(1, "es", gender="feminine")`. A short tag takes the
options of the variant it stands for. Every `to_currency` also takes `currency`, the ISO 4217
code of the amount.
"""


def power(limit: int | None) -> str:
    return f"10<sup>{len(str(limit)) - 1}</sup>" if limit else "no limit"


def currencies(language: Language) -> str:
    """List the default currency first."""
    others = [code for code in language.currencies if code != language.default_currency]
    return ", ".join([f"**{language.default_currency}**", *others])


def own_options(language: Language, form: Form) -> list[Option]:
    return [option for name, option in language.options(form).items() if name != "currency"]


def describe(option: Option) -> str:
    choices = f"One of {', '.join(f'`{c!r}`' for c in option.choices)}. " if option.choices else ""
    return f"- `{option.name}={option.default!r}`: {option.description} {choices}".rstrip()


def render() -> str:
    languages = [get_language(tag) for tag in available_languages()]
    locales = [language for language in languages if language.default_currency]
    short = {
        language.locale: language.tag for language in languages if not language.default_currency
    }
    text = HEADER.format(
        languages=len({language.tag.partition("-")[0] for language in locales}),
        locales=len(locales),
    )
    details = OPTIONS
    for language in locales:
        options = {form: own_options(language, form) for form in FORMS}
        anchor = language.tag.lower()
        cells = [
            f"`{language.tag}`",
            f"`{short[language.tag]}`" if language.tag in short else "",
            language.name,
            *(power(language.limit(form)) for form in ("cardinal", "ordinal")),
            currencies(language),
            f"[yes](#{anchor})" if any(options.values()) else "",
        ]
        text += f"| {' | '.join(cells)} |\n"
        if any(options.values()):
            details += f"\n### {language.tag}\n"
            for form, declared in options.items():
                if declared:
                    details += f"\n`to_{form}`:\n\n" + "\n".join(map(describe, declared)) + "\n"
    return text + details


def main() -> int:
    text = render()
    if "--check" in sys.argv[1:]:
        if TARGET.read_text("utf-8") == text:
            return 0
        print("LANGUAGES.md is out of date: run python tools/languages_md.py", file=sys.stderr)
        return 1
    TARGET.write_text(text, "utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
