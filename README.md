# Restful Booker test framework

Python test automation framework for
[Restful Booker Platform](https://github.com/mwinteringham/restful-booker-platform).

## Stack

- Python 3.13+
- uv
- pytest
- httpx
- DeepDiff
- Allure Report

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

Start the Restful Booker backend services:

```bash
docker compose up -d
docker compose ps
```

Run the integration tests:

```bash
uv run pytest tests/integration
```

### Service-based test selection

Integration tests are marked with every service they require. This includes both the service under test and services
used for authentication or test data setup. For example, the Booking tests have `booking`, `room`, and `auth` markers.

Run the tests affected by a service change:

```bash
uv run pytest -m auth
uv run pytest -m booking
uv run pytest -m message
uv run pytest -m room
```

As a result, `-m room` runs both Room and Booking tests, while `-m auth` also includes tests that require an
authentication token.

Test results are appended to `allure-results`, so separate test runs can be combined into one report.
To discard previous results before a new full run, use:

```bash
uv run pytest --clean-alluredir
```

With the
[Allure CLI](https://allurereport.org/docs/install/) installed, open the report using:

```bash
allure serve allure-results
```

Stop the services when they are no longer needed:

```bash
docker compose down
```

## Quality checks

```bash
uv run ruff check .
uv run ruff format --check .
```

## Continuous integration

The `Quality checks` workflow runs Ruff and unit tests without starting backend services.

The `Integration tests` workflow starts the backend with Docker Compose, waits for every service, and runs the full
integration suite. A manual workflow run can be limited to the `auth`, `booking`, `message`, or `room` dependency
marker. Raw Allure results are retained as a workflow artifact for 14 days.
