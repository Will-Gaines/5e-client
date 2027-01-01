import typer

from dnd_api.api.types import Editions
from dnd_api.api.client import DnDApiClient
from dnd_api.cli.types import (
    OutputFormat,
    OutputFormatOption,
    LevelOption,
    SchoolOption,
)
from dnd_api.cli.output import spinner, print_output

app = typer.Typer(
    name="spells",
    help="Query spell details from the DND 5e client CLI",
    no_args_is_help=True,
)


def _get_client(edition: Editions = "2014") -> DnDApiClient:
    """
    Create a DnDApiClient.

    Args:
        edition: Editions version

    Returns:
        DnDApiClient: Configured API client instance.
    """
    return DnDApiClient(edition=edition)


@app.command("list")
def list_all(
    edition: Editions = "2014",
    level: LevelOption = None,
    school: SchoolOption = None,
    output: OutputFormatOption = OutputFormat.table,
) -> None:
    """
    List all available spells based on the edition, level and school provided

    Args:
        edition: Editions version
        level: A spell level to filter results by
        school: A spell school to filter results by
        output (OutputFormat): Output format.
    """
    with spinner("Listing processes..."):
        client = _get_client(edition)
        result = client.spells.get(
            level=level,
            school=school.value if school else None,
        )

    print_output(result, output)


@app.command("get")
def get_spell(
    spell_name: str,
    edition: Editions = "2014",
    output: OutputFormatOption = OutputFormat.table,
):
    """
    Get a spell by a particular name.

    Args:
        spell_name: The name of the spell to retrieve
        edition: Rules edition to be reference (2014 or 2024. Defaults to 2014)
        output: Output format (json, table or yaml. Defaults to table)
    """
    with spinner("Listing processes..."):
        client = _get_client(edition)
        result = client.spells.get(spell_name=spell_name)

    print_output(result, output)
