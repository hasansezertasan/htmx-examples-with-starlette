# HTMX Examples with Starlette

The examples on the official HTMX site implemented using Starlette.

---

## Motivation

I want to learn and use HTMX.

Let's face it, many of us use FastAPI and ignore Starlette, which is the backend core of FastAPI. So let's experience the simplicity!

## Examples

Many of the examples from the official website are implemented.

I also added a few more examples to demonstrate the power of HTMX and explain some of the features.

Here are the examples:

- [ ] `hx-swap`: See different ways to swap content.
- [ ] SPA Approach - Dynamic Navigation

## Third Party

This project uses the following third-party libraries:

- [Pico CSS](https://github.com/picocss/pico): A tiny CSS framework, used `..classless` version.
- [asgi-htmx](https://github.com/florimondmanca/asgi-htmx)
- ...

## Tasks

The commands below can also be executed using the [xc task runner](https://xcfile.dev/), which combines the usage instructions with the actual commands. Simply run `xc`, it will popup an interactive menu with all available tasks.

### `setup`

Setup the development environment.

```bash
brew install uv
```

### `install`

Install the dependencies.

run: once

```bash
uv sync --all-groups
uv run pre-commit install
```

### `upgrade`

Requires: Install

Upgrade the dependencies.

```bash
uv lock --upgrade
uv run pre-commit autoupdate
```

### `lint`

Requires: Install

Run the linter.

```bash
typos
markdown-toc -i README.md --bullets "-"
markdownlint-cli2 .
ruff check . --fix
vulture src
yamllint .
actionlint
taplo lint
```

### `format`

Requires: Install

Run the formatter.

```bash
uv run ruff format .
taplo format
```

### `pre-commit`

Requires: Install

Run the formatter.

```bash
uv run pre-commit run --all-files
```

### `manual-test`

Run the manual test.

```bash
uv pip install -e .
uv run makefile-parser tests/Makefile.sample > output.json
```

### `test`

Requires: Install

Run the tests.

```bash
uv run pytest
```

### `ci`

Requires: install, lint, format, test

Run the tests.

```bash
echo "Running CI..."
```

### `run`

Requires: Install

Run the server.

```bash
uv run uvicorn app.main:app --port 8000 --reload
```

### `clean`

Clean the pests.

```bash
rm -rf build/
rm -rf dist/
rm -rf *.egg-info
find . -type d -name "__pycache__" -exec rm -rf {} +
find . -type d -name ".mypy_cache" -exec rm -rf {} +
find . -type d -name ".pytest_cache" -exec rm -rf {} +
find . -type d -name ".ruff_cache" -exec rm -rf {} +
find . -type f -name "*.py[cod]" -delete
find . -type f -name ".coverage" -delete
```
