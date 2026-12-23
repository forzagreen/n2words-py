# Contributing

The project uses [uv](https://docs.astral.sh/uv/):

```sh
uv sync
uv run pytest
uv run ruff check && uv run ruff format --check
uv run mypy
uv run tools/languages_md.py   # after changing what a language declares
```

## How it fits together

| File | What it decides |
| --- | --- |
| `_parsing.py` | What counts as a number, and when it is too large |
| `_options.py` | How options are declared, checked and described |
| `_currencies.py` | The nouns each language has for money |
| `_registry.py` | Which tags exist and what they resolve to |
| `languages/` | The words and the grammar, one module per variant |

A language module provides `to_cardinal`, `to_ordinal` and `to_currency`, the limit of each, and
`CURRENCIES`. `languages/en_gb.py` is a good one to read first.

- **Options are the signature.** A keyword-only parameter with its annotation and default is all
  there is to declare; `@validate_options` enforces it, and its line under `Args:` becomes the help
  text of the command line and of `LANGUAGES.md`.
- **Limits come from the scale table**, as in `1000 ** len(SCALES)`, so they cannot drift from it.
  Past the limit a language must refuse, never drop a word.
- **Related languages share a private module** (`_english.py`). Unrelated ones do not.
- **A country that only changes the currency** needs no module, just a line in `_registry.py`.

## Staying in step with JavaScript

The port says exactly what [n2words](https://github.com/forzagreen/n2words) says at the commit named
in `.github/workflows/ci.yml`, even where that looks wrong; a comment starting with "n2words" marks
such places. With a checkout of it next to this repository and Node.js installed:

```sh
uv run tools/parity.py               # compare both libraries on every language
uv run tools/parity.py fr-FR es-ES   # or on some
node tools/fixtures.mjs ../n2words tests/fixtures   # copy its test cases
node tools/vocabulary.mjs ../n2words sw-KE          # print its word tables as Python
```

A correction to the words of a language belongs in both libraries.

The two differ on purpose in only three ways:

- What they accept. `"0x10"` is not a number here and `"1_000"` is, as everywhere in Python.
- The currency noun for amounts past 2**53 in Croatian, Lithuanian, Russian, Serbian and Ukrainian.
  It depends on the last digits, which JavaScript rounds. `ROUNDED_AMOUNTS` in `tools/parity.py`
  excludes these amounts from the comparison.
- Ordinals of floats past 2**53. JavaScript spells every digit of the binary value there, but not in
  cardinals; here `1e23` is a one and 23 zeros in both.
