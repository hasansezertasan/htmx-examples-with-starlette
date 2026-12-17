# HTMX Examples with Starlette

The examples on the official HTMX site implemented using Starlette.

---

## Table of Contents

<!-- toc -->

- [Motivation](#motivation)
- [Examples](#examples)
- [Third Party](#third-party)
- [Tasks](#tasks)
  - [`setup`](#setup)
  - [`install`](#install)
  - [`vendor`](#vendor)
  - [`upgrade`](#upgrade)
  - [`lint`](#lint)
  - [`format`](#format)
  - [`hooks`](#hooks)
  - [`test`](#test)
  - [`build`](#build)
  - [`run`](#run)
  - [`clean`](#clean)

<!-- tocstop -->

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

The tools come from `.config/mise.toml`, so keep [mise](https://mise.jdx.dev/) activated in your shell.

### `setup`

Install the tools.

```bash
mise install
```

### `install`

Requires: setup

Install the dependencies and the Git hooks.

run: once

```bash
uv sync --all-groups
prek install
```

### `vendor`

Copy the front-end files pinned in `package.json` into `src/app/static/vendor`. The folder is git-ignored, and the app, the tests and the build need it.

```bash
npm ci --ignore-scripts
sh scripts/vendor.sh
```

### `upgrade`

Requires: install

Upgrade the dependencies.

```bash
uv lock --upgrade
prek update
```

### `lint`

Requires: install

Run the linters.

```bash
typos
markdownlint-cli2 --config .config/.markdownlint-cli2.yaml "**/*.md"
ruff check --no-fix .
djlint --lint src/app/templates
vulture src
yamllint -c .config/.yamllint.yaml .
taplo lint
```

### `format`

Requires: install

Run the formatters.

```bash
ruff format .
djlint --reformat src/app/templates
taplo format
markdown-toc -i README.md --bullets "-"
```

### `hooks`

Requires: install

Run all Git hooks on every file with [prek](https://prek.j178.dev), which reads `.pre-commit-config.yaml`.

```bash
prek run --all-files
```

### `test`

Requires: vendor

Run the tests. One test fetches the vendored htmx and Pico CSS files.

```bash
uv run --group test pytest
```

### `build`

Requires: vendor

Build the sdist and wheel. They ship `src/app/static/vendor`, so copy it first.

```bash
uv build
```

### `run`

Requires: vendor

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
