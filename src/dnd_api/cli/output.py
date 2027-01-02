import json
import os
from contextlib import contextmanager
from typing import Any, Generator

import requests
import typer
from rich.console import Console
from rich.json import JSON
from rich.syntax import Syntax
from rich.table import Table

from dnd_api.cli.types import OutputFormat

console = Console()
err_console = Console(stderr=True)

IS_CI = bool(os.environ.get("CI"))


def _to_dict(data: Any) -> Any:
    """
    Convert data to a dictionary representation.

    Args:
        data (Any): The data to convert.

    Returns:
        Any: Dictionary representation of the data.
    """
    if hasattr(data, "model_dump"):
        return data.model_dump()

    elif isinstance(data, list) and data and hasattr(data[0], "model_dump"):
        return [item.model_dump() for item in data]

    return data


def _format_error(e: Exception) -> str:
    """
    Extract error messages from an exception.

    Args:
        e (Exception): The exception to format.

    Returns:
        str: A user-friendly error message.
    """
    if isinstance(e, requests.HTTPError):
        response = getattr(e, "response", None)

        if response:
            try:
                detail = response.json()
                if isinstance(detail, dict):
                    message = detail.get("message", detail.get("detail", str(e)))
                else:
                    message = str(detail)

            except (ValueError, AttributeError):
                message = response.text or str(e)

            status_code = getattr(response, "status_code", None)
            return (
                f"[{status_code}] {message}"
                if isinstance(status_code, int)
                else message
            )

    return str(e)


def _print_table(data: Any) -> None:
    """
    Print data as a Rich table.

    Args:
        data (Any): The data to print. Can be a dict, list, or Pydantic model.
    """
    if isinstance(data, dict):
        _print_dict_table(data)

    elif isinstance(data, list):
        _print_list_table(data)

    else:
        console.print(data)


def _print_dict_table(data: dict[str, Any]) -> None:
    """
    Print a dictionary as a key-value table.

    Args:
        data (dict[str, Any]): The dictionary to print.
    """
    table = Table(show_header=False)
    table.add_column("Key", style="bold cyan")
    table.add_column("Value")

    for key, value in data.items():
        table.add_row(str(key), str(value))
    console.print(table)


def _print_list_table(data: list[Any]) -> None:
    """
    Print a list as a table.

    Args:
        data (list[Any]): The list to print.
    """
    if not data:
        console.print("[dim](empty)[/]")
        return

    if hasattr(data[0], "model_dump"):
        data = [item.model_dump() for item in data]

    if not isinstance(data[0], dict):
        for item in data:
            console.print(item)
        return

    headers = list(data[0].keys())
    table = Table()

    for header in headers:
        table.add_column(str(header), style="cyan")

    for row in data:
        table.add_row(*[str(row.get(h, "")) for h in headers])

    console.print(table)


def print_output(data: Any, fmt: OutputFormat) -> None:
    """
    Print data to the console with rich formatting.

    Args:
        data (Any): The data to print.
        fmt (OutputFormat): The output format to use.
    """
    data = _to_dict(data)

    if fmt == OutputFormat.json:
        console.print(JSON(json.dumps(data, default=str)))

    elif fmt == OutputFormat.yaml:
        import yaml

        yaml_str = yaml.dump(data, default_flow_style=False, sort_keys=False)
        console.print(Syntax(yaml_str, "yaml", theme="ansi_dark"))

    elif fmt == OutputFormat.table:
        _print_table(data)


@contextmanager
def spinner(message: str = "Working...") -> Generator[None, None, None]:
    """
    Context manager that displays a spinner while executing code.

    In CI environments, it is disabled. Handles known exceptions
    by displaying clean error messages without tracebacks.

    Args:
        message (str): The message to display while running.

    Yields:
        None

    Raises:
        typer.Exit: On errors (displayed cleanly without traceback).
    """
    try:
        if IS_CI:
            yield

        else:
            with console.status(f"[bold blue]{message}[/]", spinner="dots"):
                yield

    except Exception as e:
        err_console.print(f"[red]Error:[/] {_format_error(e)}")

        raise typer.Exit(1) from None
