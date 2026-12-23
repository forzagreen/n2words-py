"""Check that this port says exactly what the JavaScript library says.

Usage: python tools/parity.py [--upstream ../n2words] [--samples 400] [LANG ...]

Both libraries convert the same numbers with every combination of options, and any
difference in the words, or in whether the number is refused, is reported.
"""

from __future__ import annotations

import argparse
import json
import random
import subprocess
import sys
from collections.abc import Iterator
from concurrent.futures import ProcessPoolExecutor
from decimal import Decimal
from functools import partial
from itertools import product
from pathlib import Path
from typing import Any

from n2words import Form, Language, available_languages, get_language

FORMS: tuple[Form, ...] = ("cardinal", "ordinal", "currency")
ERRORS = {"RangeError": (ValueError, OverflowError), "TypeError": (TypeError,)}
# Where a fixed magnitude is needed for a language that has no limit.
UNLIMITED = 10**80
# The one intended difference. These languages choose the form of a currency noun from the
# last digits of the amount, which JavaScript reads from a double. Past 2**53 those digits
# are rounded there and exact here.
ROUNDED_AMOUNTS = {"hr", "lt", "ru", "sr", "uk"}
# Free-form options have no list of choices to try, so give them a recognizable value.
FREE_FORM = ("XX",)


def upstream_name(option: str) -> str:
    """Translate and_word to andWord, and and_ to and."""
    first, *rest = option.rstrip("_").split("_")
    return first + "".join(word.capitalize() for word in rest)


def option_sets(language: Language, form: Form) -> list[dict[str, Any]]:
    """List every combination of options, always naming the currency."""
    options = language.options(form)
    values: list[tuple[Any, ...]] = []
    for option in options.values():
        if option.type is bool:
            values.append((False, True))
        else:
            values.append(option.choices or (option.default, *FREE_FORM))
    return [dict(zip(options, combination, strict=True)) for combination in product(*values)]


def sample_integers(limit: int, count: int, rng: random.Random) -> Iterator[int]:
    """Pick numbers where languages tend to go wrong, then random ones of every length."""
    yield from range(min(2200, limit))
    digits = len(str(limit)) - 1
    for power in range(3, digits + 1):
        for factor in (1, 2, 3, 5, 10, 11, 21, 25, 80, 100, 101, 180, 200, 999):
            for offset in (-1, 0, 1, 5, 21, 100, 1000, 80_000):
                yield factor * 10**power + offset
    for _ in range(count):
        yield rng.randrange(10 ** rng.randint(1, digits))
        # Mostly zeros, which is where joining words get confused.
        yield int("".join(rng.choice("000000123589") for _ in range(rng.randint(3, digits))))
        # Groups of one, which is where plurals and dropped ones get confused.
        yield int(
            "".join(rng.choice(("000", "001", "001", "021", "100")) for _ in range(digits // 3))
            or 0
        )
    yield from (limit - 1, limit, limit + 1, limit * 10)


def sample_values(limit: int, form: Form, count: int, rng: random.Random) -> Iterator[str]:
    for n in sample_integers(limit, count, rng):
        yield str(n)
    if form == "ordinal":
        yield from ("0", "-1", "1.5", "")
        return
    fractions = [
        "0",
        "00",
        "5",
        "05",
        "50",
        "007",
        "010",
        "14",
        "99",
        "999",
        "001",
        "01",
        "1",
        "10",
    ]
    fractions += [str(rng.randrange(10 ** rng.randint(1, 30))) for _ in range(count // 8)]
    for fraction in fractions:
        for integer in (
            "0",
            "1",
            "2",
            "5",
            "11",
            "21",
            "100",
            "1000",
            "1000000",
            "-0",
            "-1",
            "-42",
        ):
            yield f"{integer}.{fraction}"
    yield from ("-1", "-21", "-1000000", "1e3", "1.5e-3", "-2.50E2", ".5", "", "abc", "1,5")


def requests(
    language: Language, count: int, seed: int
) -> Iterator[tuple[Form, str, dict[str, Any]]]:
    """Try every number with the first options, and a share of them with each other set."""
    for form in FORMS:
        rng = random.Random(f"{seed} {language.tag} {form}")
        values = list(sample_values(language.limit(form) or UNLIMITED, form, count, rng))
        first, *others = option_sets(language, form)
        for value in values:
            yield form, value, first
        for options in others:
            share = min(len(values), max(300, 3 * len(values) // len(others)))
            for value in rng.sample(values, share):
                yield form, value, options


def ask_upstream(oracle: list[str], batch: list[dict[str, Any]]) -> list[dict[str, str]]:
    lines = "".join(json.dumps(request) + "\n" for request in batch)
    result = subprocess.run(oracle, input=lines, capture_output=True, text=True, check=True)
    return [json.loads(line) for line in result.stdout.splitlines()]


def is_intended(tag: str, form: Form, value: str) -> bool:
    primary = tag.partition("-")[0]
    return form == "currency" and primary in ROUNDED_AMOUNTS and abs(Decimal(value)) > 2**53


def differences(tag: str, oracle: list[str], count: int, seed: int) -> tuple[int, list[str]]:
    """Return how many conversions were compared and a description of each mismatch."""
    language = get_language(tag)
    cases = list(requests(language, count, seed))
    batch = [
        {
            "lang": tag,
            "form": form,
            "type": "string",
            "value": value,
            "options": {upstream_name(name): option for name, option in options.items()},
        }
        for form, value, options in cases
    ]
    found = []
    for (form, value, options), answer in zip(cases, ask_upstream(oracle, batch), strict=True):
        expected = answer.get("words", answer.get("error"))
        try:
            actual = getattr(language, f"to_{form}")(value, **options)
        except Exception as error:
            if "error" in answer and isinstance(error, ERRORS.get(answer["error"], ())):
                continue
            actual = f"{type(error).__name__}: {error}"
        if actual != expected and not is_intended(tag, form, value):
            found.append(
                f"{form} {value!r} {options}\n  upstream: {expected!r}\n  here:     {actual!r}"
            )
    return len(cases), found


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument("languages", nargs="*", metavar="LANG", help="tags to check (default: all)")
    parser.add_argument("--upstream", type=Path, default=Path(__file__).parents[2] / "n2words")
    parser.add_argument("--samples", type=int, default=400, help="random numbers per form")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--show", type=int, default=10, help="differences to print per language")
    parser.add_argument("--jobs", type=int, default=2, help="languages to check at once")
    args = parser.parse_args()

    oracle = ["node", str(Path(__file__).with_name("oracle.mjs")), str(args.upstream)]
    tags = args.languages or available_languages()
    failed = False
    with ProcessPoolExecutor(args.jobs) as pool:
        compare = partial(differences, oracle=oracle, count=args.samples, seed=args.seed)
        for tag, (compared, found) in zip(tags, pool.map(compare, tags), strict=True):
            failed = failed or bool(found)
            print(f"{tag}: {len(found)} differences in {compared} conversions")
            for difference in found[: args.show]:
                print(difference)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
