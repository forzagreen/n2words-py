"""Language options, declared once: in the signature of the function that takes them.

A language writes its options as ordinary keyword-only parameters. The annotation gives
the type (``bool``, ``str``, or a ``Literal`` for a fixed set of choices) and the default
gives the default. Validation, the command line and the docs all read them from there, and
the ``Args:`` section of the docstring describes them.
"""

from __future__ import annotations

import inspect
import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from functools import cache, wraps
from typing import Literal, ParamSpec, TypeAlias, get_args, get_origin, get_type_hints

P = ParamSpec("P")

Gender: TypeAlias = Literal["masculine", "feminine"]


@dataclass(frozen=True, slots=True)
class Option:
    """A keyword option that a language accepts."""

    name: str
    type: type[bool] | type[str]
    default: bool | str | None
    """The value used when the option is omitted, or None if it is required."""
    choices: tuple[str, ...] = ()
    """The allowed values, or () if any value of the right type will do."""
    description: str = ""

    def check(self, value: object) -> None:
        """Raise unless value is acceptable for this option.

        Raises:
            TypeError: If value has the wrong type.
            ValueError: If value is not one of the choices.
        """
        if not isinstance(value, self.type):
            raise TypeError(
                f"{self.name} must be a {self.type.__name__}, got {type(value).__name__}"
            )
        if self.choices and value not in self.choices:
            raise ValueError(
                f"{self.name} must be one of: {', '.join(self.choices)}; got {value!r}"
            )


@cache
def options_of(function: Callable[..., str]) -> Mapping[str, Option]:
    """Read the options a function declares in its signature."""
    hints = get_type_hints(function)
    descriptions = _describe_arguments(function)
    options = {}
    for name, parameter in inspect.signature(function).parameters.items():
        if parameter.kind is not parameter.KEYWORD_ONLY:
            continue
        hint = hints[name]
        choices = get_args(hint) if get_origin(hint) is Literal else ()
        options[name] = Option(
            name,
            type=str if choices else hint,
            default=parameter.default,
            choices=choices,
            description=descriptions.get(name, ""),
        )
    return options


def _describe_arguments(function: Callable[..., str]) -> dict[str, str]:
    """Read the Args section of a docstring, each entry as one line."""
    _, _, section = (inspect.getdoc(function) or "").partition("\nArgs:\n")
    section, _, _ = section.partition("\n\n")
    entries = re.split(r"^ {4}(\w+): ", section, flags=re.MULTILINE)
    return {
        name: " ".join(text.split())
        for name, text in zip(entries[1::2], entries[2::2], strict=True)
    }


def validate_options(function: Callable[P, str]) -> Callable[P, str]:
    """Check keyword options against the function's signature before calling it.

    Without this a typo such as ``gender="femenine"`` would quietly fall through to the
    default branch and produce the wrong words.
    """

    @wraps(function)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> str:
        if kwargs:
            options = options_of(function)
            for name, value in kwargs.items():
                if name not in options:
                    expected = ", ".join(options) or "no options"
                    raise TypeError(f"unknown option {name!r}; expected: {expected}")
                options[name].check(value)
        return function(*args, **kwargs)

    return wrapper
