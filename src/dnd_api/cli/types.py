"""Shared types for the CLI application structure"""

import typing as t
from enum import Enum

import typer


class OutputFormat(str, Enum):
    """Output format options."""

    json = "json"
    table = "table"
    yaml = "yaml"

    def __str__(self) -> str:
        return self.value


class SpellSchool(str, Enum):
    """Spell school options."""

    abjuration = "abjuration"
    conjuration = "conjuration"
    divination = "divination"
    enchantment = "enchantment"
    evocation = "evocation"
    illusion = "illusion"
    necromancy = "necromancy"
    transmutation = "transmutation"


OutputFormatOption = t.Annotated[
    OutputFormat,
    typer.Option(
        "--output",
        "-o",
        help="Output format.",
    ),
]

LevelOption = t.Annotated[
    int | None, typer.Option("--level", "-l", help="Spell level", ge=0, le=9)
]

SchoolOption = t.Annotated[
    SpellSchool,
    typer.Option(
        "--school",
        "-s",
        help="Spell school",
    ),
]
