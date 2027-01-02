# 5e-client

A Python client and command-line interface for the public [D&D 5e API](https://docs.dnd5eapi.co/). The package currently provides typed API access and CLI commands for looking up spells from the 2014 and 2024 rules editions.

## Development

This repository uses [Mise](https://mise.jdx.dev/) to manage development tools and project tasks, [uv](https://docs.astral.sh/uv/) to manage Python dependencies and the virtual environment, and [pre-commit](https://pre-commit.com/) to run checks before commits.


## Features

This package currently supports features primarily for spells. This includes:
- List all spells for the selected edition.
- Filter spell lists by level or school.
- Retrieve details for an individual spell by name.
- Format output as a terminal table, JSON, or YAML.

The package supports both the 2014 and 2024 editions of the rules in the API.

The CLI is built with [Typer](https://typer.tiangolo.com/), and API requests use [Requests](https://requests.readthedocs.io/). Responses are validated and modeled with [Pydantic models](https://pydantic.dev/docs/validation/latest/get-started/)

### Set up the development environment

From a clone of the repository:

```bash
git clone https://github.com/Will-Gaines/5e-client.git
cd 5e-client
mise install
mise run sync
```

Mise installs the configured tools (`uv`, GitHub CLI, and Ruff). The `sync` task installs the project and development dependencies and sets up the pre-commit hooks.

If you prefer to use uv directly for environment setup:
```bash
uv sync --all-groups --locked
```

Run the CLI from the development environment with:
```bash
uv run dnd-api --help
```

### Checks
Run the test suite with the Mise task:
```bash
mise run unit-test
```

Run the configured pre-commit hooks across the repository with:
```bash
pre-commit run --all-files
```

The hooks include Ruff linting and formatting, `pyupgrade`, and basic whitespace, YAML, and commit-branch checks.


## Requirements

- Python 3.11 or newer.
- Network access to the D&D 5e API when using the client or CLI.

## Installation

### CLI Installation
Install the package directly from GitHub with pip:
```bash
python -m pip install "git+https://github.com/Will-Gaines/5e-client.git"
```

Or install the CLI in an isolated tool environment with uv:
```bash
uv tool install "git+https://github.com/Will-Gaines/5e-client.git"
```

Both installation methods provide the `dnd-api` command.

### Project Installation
It can also be installed in a project you are working on.

Via pip:
```bash
python pip install "git+https://github.com/Will-Gaines/5e-client.git"
```

via uv:
```bash
uv add "git+https://github.com/Will-Gaines/5e-client.git"
```


## Usage

Show the available commands:
```bash
dnd-api --help
dnd-api spells --help
```

List spells (the default edition is 2014):
```bash
dnd-api spells list
```

Filter by edition, level, or school, and choose an output format:
```bash
dnd-api spells list --edition 2024 --level 3 --school evocation --output json
```

Retrieve a spell by name:
```bash
dnd-api spells get fireball --edition 2014 --output yaml
```

Available output formats are `table` (the default), `json`, and `yaml`. Add `--verbose` before the subcommand to enable verbose logging:
```bash
dnd-api --verbose spells list
```


## Planned features
Work will continue to add support for additional endpoint groups, such as:
- Classes and subclasses
- Feats
- Classes
- Character data

I will also be aiming to include the package in [GorillaOfDestiny's Spellwriting package](https://github.com/GorillaOfDestiny/SpellWriting) to be able to pull spell details direct from the API before writing a spell diagram.
This will initially be done via a personal fork of the project.
