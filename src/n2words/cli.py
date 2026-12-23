"""The ``n2words`` command.

Nothing about a language is written here. The flags, their choices and their help come
from the options each language declares, so ``n2words --help --lang ar`` documents Arabic.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from collections.abc import Sequence
from importlib.metadata import version
from typing import Any

from n2words._options import Option
from n2words._parsing import describe_limit
from n2words._registry import FORMS, Form, Language, available_languages, get_language

EPILOG = """\
examples:
  n2words 42
  n2words 42 --lang fr --ordinal
  n2words 42.50 --lang en-US --currency EUR
  n2words 101 --lang es --gender feminine
  printf '1\\n2\\n' | n2words --lang de --json

exit status:
  0 if every number was converted, 1 if any was refused, 2 if the command is wrong
"""


def main(arguments: Sequence[str] | None = None) -> int:
    """Run the command and return its exit status."""
    try:
        return _run(arguments)
    except BrokenPipeError:
        # The reader, such as `head`, has seen enough. Python would complain again when
        # it flushes stdout on exit, so give it somewhere to flush to.
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        return 0


def _run(arguments: Sequence[str] | None) -> int:
    # Which flags exist depends on the language and the form, so find those two first.
    parser = _parser()
    known, _ = _parser(add_help=False).parse_known_args(arguments)
    if known.list:
        _print_languages(as_json=known.json)
        return 0
    try:
        language = get_language(known.lang)
    except LookupError as error:
        parser.error(str(error))
    form: Form = "currency" if known.currency else known.form

    _add_language_options(parser, language, form)
    args = parser.parse_args(arguments)
    given = {name: getattr(args, name) for name in language.options(form)}
    options = {name: value for name, value in given.items() if value is not None}
    if form == "currency":
        _check_currency(parser, language, options.get("currency", language.default_currency))
    if not args.values and sys.stdin.isatty():
        parser.error("no numbers to convert: pass some, or pipe them in")

    status = 0
    read_stdin = args.values in ([], ["-"])
    for value in map(str.strip, sys.stdin) if read_stdin else args.values:
        if args.json:
            if value:
                record = _record(language, form, value, options)
                print(json.dumps(record, ensure_ascii=False))
                status |= "error" in record
            continue
        try:
            # A blank line stays blank, so that the output lines up with the input.
            print(_convert(language, form, value, options) if value else "")
        except (ValueError, OverflowError) as error:
            print(f"n2words: {value}: {error}", file=sys.stderr)
            status = 1
    return status


def _convert(language: Language, form: Form, value: str, options: dict[str, bool | str]) -> str:
    match form:
        case "cardinal":
            return language.to_cardinal(value, **options)
        case "ordinal":
            return language.to_ordinal(value, **options)
        case "currency":
            return language.to_currency(value, **options)


def _record(
    language: Language, form: Form, value: str, options: dict[str, bool | str]
) -> dict[str, Any]:
    """Convert a number to the object that --json prints."""
    defaults = {name: option.default for name, option in language.options(form).items()}
    record: dict[str, Any] = {
        "input": value,
        "lang": language.tag,
        "form": form,
        "options": defaults | options,
    }
    try:
        record["words"] = _convert(language, form, value, options)
    except (ValueError, OverflowError) as error:
        record["error"] = {"type": type(error).__name__, "message": str(error)}
    return record


def _parser(*, add_help: bool = True) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="n2words",
        description="Convert numbers to words.",
        epilog=EPILOG,
        formatter_class=argparse.RawDescriptionHelpFormatter,
        allow_abbrev=False,
        add_help=add_help,
    )
    parser.add_argument(
        "values",
        nargs="*",
        metavar="NUMBER",
        help='numbers to convert, or "-" to read one per line from standard input (default)',
    )
    parser.add_argument(
        "-l",
        "--lang",
        default="en",
        metavar="TAG",
        help="language, such as fr, en-GB or zh-Hans-CN (default: en); "
        "with --help, also lists its options",
    )
    forms = parser.add_mutually_exclusive_group()
    forms.add_argument("-f", "--form", choices=FORMS, default="cardinal")
    forms.add_argument(
        "--ordinal", action="store_const", dest="form", const="ordinal", help="same as -f ordinal"
    )
    forms.add_argument(
        "--currency",
        type=str.upper,
        metavar="CODE",
        help="convert an amount in this currency, such as EUR; "
        "use -f currency for the one of the country",
    )
    parser.add_argument(
        "-j", "--json", action="store_true", help="print one JSON object per number"
    )
    parser.add_argument("--list", action="store_true", help="list the languages and exit")
    if add_help:
        parser.add_argument("--version", action="version", version=version("n2words"))
    return parser


def _add_language_options(parser: argparse.ArgumentParser, language: Language, form: Form) -> None:
    limit = language.limit(form)
    largest = f"up to {describe_limit(limit)}" if limit else "of any size"
    title = f"{language.name} ({language.tag}), {form} numbers {largest}"
    description = None
    if form == "currency":
        description = f"currencies: {', '.join(language.currencies)}"
    elif not language.options(form):
        # argparse leaves out a group that is entirely empty.
        description = "no options"
    group = parser.add_argument_group(title, description)
    for option in language.options(form).values():
        if option.name == "currency":
            continue  # --currency also selects the form, so it is always there
        flag = "--" + option.name.strip("_").replace("_", "-")
        details: dict[str, Any] = {"dest": option.name, "default": None}
        if option.type is str:
            details |= {
                "choices": option.choices or None,
                "metavar": None if option.choices else "TEXT",
            }
        elif option.name.startswith("no_"):
            details["action"] = "store_true"
        else:
            details["action"] = argparse.BooleanOptionalAction
        group.add_argument(flag, help=_describe(option), **details)


def _describe(option: Option) -> str:
    default = option.default
    if isinstance(default, bool):
        default = "yes" if default else "no"
    return f"{option.description} (default: {default})".replace("%", "%%")


def _check_currency(
    parser: argparse.ArgumentParser, language: Language, currency: str | None
) -> None:
    available = ", ".join(language.currencies)
    if currency is None:
        parser.error(
            f"{language.tag} names a language, not a country, so it has no default currency: "
            f"pass --currency ({available}) or use a regional tag such as {language.locale}"
        )
    if currency not in language.currencies:
        parser.error(f"{language.tag} has no words for {currency}; it can name: {available}")


def _print_languages(*, as_json: bool) -> None:
    languages = [get_language(tag) for tag in available_languages()]
    if as_json:
        print(json.dumps([_summary(language) for language in languages], ensure_ascii=False))
        return
    width = max(len(language.tag) for language in languages)
    for language in languages:
        print(f"{language.tag:{width}}  {language.name}")


def _summary(language: Language) -> dict[str, Any]:
    forms = {}
    for form in FORMS:
        limit = language.limit(form)
        forms[form] = {
            "largest": describe_limit(limit) if limit else None,
            "options": {
                name: {
                    "type": option.type.__name__,
                    "default": option.default,
                    "choices": option.choices or None,
                    "description": option.description,
                }
                for name, option in language.options(form).items()
            },
        }
    return {
        "lang": language.tag,
        "name": language.name,
        "locale": language.locale,
        "forms": forms,
    }
