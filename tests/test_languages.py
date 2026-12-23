"""Looking languages up, and what each of them promises."""

from __future__ import annotations

import re
import subprocess
import sys

import pytest
from hypothesis import given
from hypothesis import strategies as st

from n2words import Language, available_languages, get_language, to_cardinal, to_currency
from n2words._registry import FORMS, Form

TAGS = available_languages()
LOCALES = [tag for tag in TAGS if get_language(tag).default_currency]
BARE_TAGS = [tag for tag in TAGS if tag not in LOCALES]
# Locales with words of their own, which is all that is worth testing at length.
IMPLEMENTATIONS = sorted({get_language(tag).locale for tag in TAGS})


def test_counts() -> None:
    assert len(LOCALES) == 74
    assert len(BARE_TAGS) == 47
    assert len(IMPLEMENTATIONS) == 60
    assert len({tag.partition("-")[0] for tag in TAGS}) == 51
    assert list(TAGS) == sorted(TAGS)


@pytest.mark.parametrize("tag", ["zh-Hans-CN", "zh-hans-cn", "ZH_HANS_CN", "zh_Hans_CN"])
def test_lookup_forgives_case_and_underscores(tag: str) -> None:
    assert get_language(tag).tag == "zh-Hans-CN"


@pytest.mark.parametrize(
    ("tag", "suggestion"),
    [
        ("pt", "try pt-BR, pt-PT"),
        ("zh-TW", "try zh-Hans-CN, zh-Hant-TW"),
        ("de-AT", "try de, de-DE"),
        ("", "unknown language: ''$"),
        ("../en", "unknown language"),
    ],
)
def test_unknown_language(tag: str, suggestion: str) -> None:
    with pytest.raises(LookupError, match=suggestion):
        get_language(tag)


def test_languages_compare_by_value() -> None:
    assert get_language("en_us") == get_language("en-US") != get_language("en")
    assert repr(get_language("en")) == (
        "Language(tag='en', name='English', locale='en-US', default_currency=None)"
    )


def test_locales_share_words_but_not_currency() -> None:
    australian, british = get_language("en-AU"), get_language("en-GB")

    assert australian.to_cardinal(101) == british.to_cardinal(101)
    assert australian.to_currency(2) == "two dollars"
    assert british.to_currency(2) == "two pounds"
    assert australian.to_currency(2, currency="GBP") == "two pounds"


@pytest.mark.parametrize("tag", BARE_TAGS)
def test_bare_tag_speaks_for_its_locale(tag: str) -> None:
    bare = get_language(tag)
    locale = get_language(bare.locale)

    assert bare.to_cardinal(1234567) == locale.to_cardinal(1234567)
    assert bare.to_ordinal(1234567) == locale.to_ordinal(1234567)
    with pytest.raises(TypeError, match=f"such as '{bare.locale}'"):
        bare.to_currency(5)
    code = locale.default_currency
    assert code is not None
    assert bare.to_currency(5, currency=code) == locale.to_currency(5)


def test_languages_are_imported_when_needed() -> None:
    script = (
        "import sys, n2words; n2words.to_cardinal(1, 'fr'); "
        "print(*(m for m in sys.modules if m.startswith('n2words.languages.')))"
    )
    result = subprocess.run(
        [sys.executable, "-c", script], capture_output=True, text=True, check=True
    )
    assert result.stdout.split() == ["n2words.languages._french", "n2words.languages.fr_fr"]


def test_default_language_is_english() -> None:
    assert to_cardinal(42) == to_cardinal(42, "en") == to_cardinal(42, lang="en-US")
    with pytest.raises(TypeError, match="no default currency"):
        to_currency(42)


# A Latin letter next to a Cyrillic or Greek one is a look-alike typed by mistake.
MIXED_SCRIPTS = re.compile(r"[a-zA-Z][\u0370-\u04ff]|[\u0370-\u04ff][a-zA-Z]")


def assert_well_formed(words: str) -> None:
    assert words
    assert words == words.strip()
    assert "  " not in words
    assert "None" not in words
    assert not re.search(r"\d", words)
    assert not MIXED_SCRIPTS.search(words)


def refuse(language: Language, form: Form, value: int) -> None:
    with pytest.raises(OverflowError, match="largest supported value"):
        getattr(language, f"to_{form}")(value)


@pytest.mark.parametrize("form", FORMS)
@pytest.mark.parametrize("tag", IMPLEMENTATIONS)
def test_range(tag: str, form: Form) -> None:
    """Every power of ten up to the limit has words of its own; past it, none do."""
    language = get_language(tag)
    convert = getattr(language, f"to_{form}")
    limit = language.limit(form)

    powers = [10**n for n in range(70) if limit is None or 10**n < limit]
    spelled = [convert(n) for power in powers for n in (power, power + 1, 2 * power)]
    spelled = list(dict.fromkeys(spelled))
    for words in spelled:
        assert_well_formed(words)
    # 1 + 1 and 2 * 1 are the only two that coincide.
    assert len(spelled) == 3 * len(powers) - 1

    if limit is None:
        assert_well_formed(convert(10**4000))
        assert_well_formed(convert(int("123" * 1400)))
    else:
        assert_well_formed(convert(limit - 1))
        refuse(language, form, limit)
        refuse(language, form, 10 * limit)


@pytest.mark.parametrize("form", FORMS)
@pytest.mark.parametrize("tag", IMPLEMENTATIONS)
def test_neighbours_never_read_alike(tag: str, form: Form) -> None:
    """20th is not 21st, and 11,000 is not 10,001."""
    convert = getattr(get_language(tag), f"to_{form}")
    confusable = (1, 2, 10, 11, 12, 20, 21, 100, 101, 110, 120, 121, 200, 300)
    numbers = {
        *range(1, 1001),
        *(
            count * scale + rest
            for scale in (1000, 1_000_000)
            for count in confusable
            for rest in (0, *confusable)
        ),
    }
    seen: dict[str, int] = {}
    for n in sorted(numbers):
        words = convert(n)
        assert seen.setdefault(words, n) == n, words


@pytest.mark.parametrize("tag", IMPLEMENTATIONS)
@given(data=st.data())
def test_any_number_is_spelled_or_refused(tag: str, data: st.DataObject) -> None:
    language = get_language(tag)
    value = data.draw(
        st.integers()
        | st.integers(0, 10**20)
        | st.floats()
        | st.decimals()
        | st.from_regex(r"-?\d{1,30}(\.\d{0,12})?(e-?\d{1,2})?", fullmatch=True)
    )
    for form in FORMS:
        try:
            words = getattr(language, f"to_{form}")(value)
        except (ValueError, OverflowError):
            continue
        assert_well_formed(words)
