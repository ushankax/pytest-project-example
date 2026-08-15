# Restful Booker test framework

Python test automation framework for
[Restful Booker Platform](https://github.com/mwinteringham/restful-booker-platform).

## Stack

- Python 3.13+
- uv
- pytest
- httpx
- DeepDiff

## Setup

```bash
uv sync
uv run pytest tests/unit
```

## Configuration

Configuration is read from environment variables and represented by frozen dataclasses.

Copy the example and keep credentials in the local `.env` file:

```bash
cp .env.example .env
```

`.env` is excluded from Git.

## Integration tests

Start Restful Booker Platform, then run:

```bash
uv run pytest tests/integration
```

## Quality checks

```bash
uv run ruff check .
uv run ruff format --check .
```
