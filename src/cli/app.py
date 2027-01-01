import logging
import sys
import typing as t
from importlib import metadata

import typer

from src.cli.groups import spells

app = typer.Typer(
    name="grid",
    help="Command line interface for the Grid API.",
    no_args_is_help=True,
    pretty_exceptions_enable=False,
)
app.add_typer(spells.app, name="spells")


def version_callback(value: bool) -> None:
    """
    Print version and exit.

    Args:
        value (bool): Whether the version flag was provided.

    Raises:
        typer.Exit: Exits the application after printing version.
    """
    if value:
        typer.echo(metadata.version("5e-client"))
        raise typer.Exit()


@app.callback()
def main(
    version: t.Annotated[
        t.Optional[bool],
        typer.Option(
            "--version",
            "-V",
            help="Show version and exit.",
            callback=version_callback,
            is_eager=True,
        ),
    ] = None,
    verbose: t.Annotated[
        bool, typer.Option("--verbose", "-v", help="Enable verbose logging.")
    ] = False,
) -> None:
    """
    Grid CLI - Command line interface for the Grid API.

    Args:
        version (bool | None): Show version and exit.
        verbose (bool): Enable verbose logging.
    """
    if verbose:
        logging.basicConfig(
            level=logging.DEBUG,
            format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            stream=sys.stderr,
        )
