"""Georgian: counts in twenties, and words lose their final vowel inside a number.

30 is "ოცდაათი" (twenty-and-ten); 100 is "ასი" but 101 is "ას ერთი".
"""

from __future__ import annotations

from n2words._currencies import KA as CURRENCIES
from n2words._options import validate_options
from n2words._parsing import Number, parse_cardinal, parse_money, parse_ordinal
from n2words._spelling import fraction_words, split_groups

_BELOW_TWENTY = """
    ნული ერთი ორი სამი ოთხი ხუთი ექვსი შვიდი რვა ცხრა
    ათი თერთმეტი თორმეტი ცამეტი თოთხმეტი თხუთმეტი თექვსმეტი ჩვიდმეტი თვრამეტი ცხრამეტი
""".split()
# Twenty, forty, sixty and eighty.
_SCORES = ["", *"ოცი ორმოცი სამოცი ოთხმოცი".split()]
# What goes before "hundred" from one hundred to nine hundred.
_HUNDRED_PREFIXES = ["", "", *"ორ სამ ოთხ ხუთ ექვს შვიდ რვა ცხრა".split()]
# _SCALES[i] names 1000 ** i.
_SCALES = ["", *"ათასი მილიონი მილიარდი ტრილიონი კვადრილიონი კვინტილიონი სექსტილიონი".split()]
# The ordinals up to nine.
_ORDINALS = ["", *"პირველი მეორე მესამე მეოთხე მეხუთე მეექვსე მეშვიდე მერვე მეცხრე".split()]
_ZERO = "ნული"
_MINUS = "მინუს"
_POINT = "მთელი"

CARDINAL_LIMIT = ORDINAL_LIMIT = CURRENCY_LIMIT = 1000 ** len(_SCALES)


def _stem(word: str) -> str:
    return word[:-1] if word.endswith(("ი", "ა")) else word


def _below_hundred(n: int) -> str:
    """Spell 1 to 99."""
    if n < 20:
        return _BELOW_TWENTY[n]
    scores, rest = divmod(n, 20)
    if not rest:
        return _SCORES[scores]
    return f"{_stem(_SCORES[scores])}და{_BELOW_TWENTY[rest]}"


def _below_thousand(n: int) -> str:
    hundreds, rest = divmod(n, 100)
    if not hundreds:
        return _below_hundred(rest)
    hundred = f"{_HUNDRED_PREFIXES[hundreds]}ასი"
    return f"{_stem(hundred)} {_below_hundred(rest)}" if rest else hundred


def _integer(n: int) -> str:
    words: list[str] = []
    for power, group in reversed(list(enumerate(split_groups(n)))):
        if not group:
            continue
        if power == 0:
            words.append(_below_thousand(group))
        elif power == 1:
            if group > 1:
                words.append(_stem(_below_thousand(group)))
            words.append("ათას" if n % 1000 else "ათასი")
        else:
            words += [_below_thousand(group), _SCALES[power]]
    return " ".join(words) or _ZERO


@validate_options
def to_cardinal(value: Number, /) -> str:
    """Spell a number.

    >>> to_cardinal(2_055)
    'ორ ათას ორმოცდათხუთმეტი'
    """
    negative, integer, fraction = parse_cardinal(
        value, CARDINAL_LIMIT, fraction_limit=CARDINAL_LIMIT
    )
    words = [_MINUS] if negative else []
    words.append(_integer(integer))
    if fraction:
        words += [_POINT, *fraction_words(fraction, _ZERO, _integer)]
    return " ".join(words)


@validate_options
def to_ordinal(value: Number, /) -> str:
    """Spell a position.

    >>> to_ordinal(1), to_ordinal(100)
    ('პირველი', 'მეასე')
    """
    n = parse_ordinal(value, ORDINAL_LIMIT)
    return _ORDINALS[n] if n <= 9 else f"მე{_stem(_integer(n))}ე"


@validate_options
def to_currency(value: Number, /, *, currency: str = "GEL") -> str:
    """Spell an amount of money.

    Args:
        value: The amount to spell.
        currency: The ISO 4217 code of the currency.

    >>> to_currency(2.5)
    'ორი ლარი ორმოცდაათი თეთრი'
    """
    amount = parse_money(value, currency, CURRENCIES, CURRENCY_LIMIT)
    words = [_MINUS] if amount.negative else []
    for count, noun, _ in amount.parts():
        words += [_integer(count), noun[0]]
    return " ".join(words)
