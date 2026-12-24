# n2words

[![CI](https://github.com/forzagreen/n2words-py/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/forzagreen/n2words-py/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/n2words)](https://pypi.org/project/n2words/)
[![Python versions](https://img.shields.io/pypi/pyversions/n2words)](https://pypi.org/project/n2words/)
[![License: MIT](https://img.shields.io/pypi/l/n2words)][license]

Convert numbers to words in 51 languages: cardinals, ordinals and currency.

```python
>>> from n2words import to_cardinal, to_ordinal, to_currency

>>> to_cardinal(1234)
'one thousand two hundred thirty-four'
>>> to_ordinal(42, "fr")
'quarante-deuxième'
>>> to_currency(42.50, "de-DE")
'zweiundvierzig Euro und fünfzig Cent'

```

It has no dependencies, is fully typed, and imports only the languages you use.

This is the Python port of the JavaScript library [n2words][js]. It aims for the same languages and
the same words, but new languages and corrections land there first, so this port can be behind;
[LANGUAGES.md][languages] lists what it supports today. There is a Rust port too, [n2words-rs][rs].

## Install

```sh
pip install n2words
```

Python 3.11 or later.

## Languages

The second argument is a [BCP 47][bcp47] tag, English by default. A short tag such as `"es"` works
for most languages; a regional one such as `"es-MX"` picks a variant. Case does not matter, and
`"es_MX"` works too.

```python
>>> to_cardinal(1_000_000_000, "es-ES"), to_cardinal(1_000_000_000, "es-US")
('mil millones', 'un billón')
>>> to_cardinal(95, "fr-FR"), to_cardinal(95, "fr-BE")
('quatre-vingt-quinze', 'nonante-cinq')

```

Portuguese, Chinese, Serbian and Amharic have no short tag, because their variants differ too much
for the library to choose one for you:

```python
>>> to_cardinal(16, "pt")
Traceback (most recent call last):
LookupError: unknown language: 'pt'; try pt-BR, pt-PT

```

[LANGUAGES.md][languages] lists every tag with its largest number, currencies and options.

### Many numbers

Look the language up once and keep it:

```python
>>> from n2words import get_language

>>> japanese = get_language("ja")
>>> [japanese.to_cardinal(n) for n in (1, 10, 10_000)]
['一', '十', '一万']
>>> japanese.name, japanese.locale, japanese.currencies
('Japanese', 'ja-JP', ('JPY',))

```

`available_languages()` returns every tag.

## Options

Some languages need to know more than the number. Their options are keyword arguments:

```python
>>> to_cardinal(21, "ru", gender="feminine")
'двадцать одна'
>>> to_cardinal(1999, "en", hundred_pairing=True)
'nineteen hundred ninety-nine'
>>> to_cardinal(101, "en", and_=True)
'one hundred and one'

```

A misspelled option or value is an error, never ignored:

```python
>>> to_cardinal(1, "es", gender="femenine")
Traceback (most recent call last):
ValueError: gender must be one of: masculine, feminine; got 'femenine'

```

## Currency

A regional tag implies a currency. A short tag names a language, not a country, so there you say
which one:

```python
>>> to_currency(1.01, "en-US"), to_currency(1.01, "en-GB")
('one dollar and one cent', 'one pound and one penny')
>>> to_currency(5, "en", currency="KES")
'five shillings'

```

Currencies have their own subunits: a Tunisian dinar divides into 1000 millimes, and a yen does
not divide at all. Digits finer than the subunit are dropped, not rounded.

```python
>>> to_currency("1.5", "en", currency="TND")
'one dinar and five hundred millimes'
>>> to_currency(1.5, "ja-JP")
Traceback (most recent call last):
ValueError: JPY has no subunit, so 1.5 cannot be spelled

```

## Numbers

Pass an `int` of any size, a `float`, a `Decimal`, or text. Text and `Decimal` keep every digit,
including trailing zeros; a float is read the way Python prints it.

```python
>>> from decimal import Decimal

>>> to_cardinal(3.14), to_cardinal(Decimal("3.140"))
('three point fourteen', 'three point one hundred forty')
>>> to_cardinal("-1e21")
'minus one sextillion'

```

When a number cannot be spelled you get an exception, not wrong words:

| Exception | Reason |
| --- | --- |
| `TypeError` | Not a number (`bool` included), an unknown option, or a currency is needed |
| `ValueError` | Not finite, not numeric text, or not a valid choice for an option |
| `OverflowError` | Larger than the language has words for |
| `LookupError` | Unknown language |

## Static typing

The functions above accept any language, so a type checker cannot know which options are valid. If
you want that checked, or completed by your editor, import the language's module:

```python
>>> from n2words.languages import ar_sa

>>> ar_sa.to_cardinal(3, gender="feminine", case="genitive")
'ثلاث'

```

## Command line

```console
$ n2words 42 --lang fr
quarante-deux
$ n2words 42.50 --lang en-US --currency EUR
forty-two euro and fifty cents
$ printf '1\n2\n' | n2words --lang es --ordinal
primero
segundo
$ n2words --help --lang ar   # the options of Arabic
```

`--json` prints one JSON object per number, and `--list` prints every language.

## Coming from num2words

| num2words | n2words |
| --- | --- |
| `num2words(42)` | `to_cardinal(42, "en-GB")`, or `"en"` for American English |
| `num2words(42, lang="fr")` | `to_cardinal(42, "fr")` |
| `num2words(42, to="ordinal")` | `to_ordinal(42)` |
| `num2words(42.5, to="currency", currency="USD")` | `to_currency(42.5, currency="USD")` |
| `NotImplementedError` for an unknown language | `LookupError` |

The words themselves can differ. There is no equivalent of `to="year"` or `to="ordinal_num"`.

## License

[MIT][license]

[js]: https://github.com/forzagreen/n2words
[rs]: https://github.com/forzagreen/n2words-rs
[languages]: https://github.com/forzagreen/n2words-py/blob/main/LANGUAGES.md
[license]: https://github.com/forzagreen/n2words-py/blob/main/LICENSE
[bcp47]: https://www.rfc-editor.org/info/bcp47
