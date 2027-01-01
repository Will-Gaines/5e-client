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


OutputFormatOption = t.Annotated[
    OutputFormat,
    typer.Option(
        "--output",
        "-o",
        help="Output format.",
    ),
]
