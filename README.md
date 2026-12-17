# HTMX Examples with Starlette

[![CI](https://github.com/hasansezertasan/htmx_examples_with_starlette/actions/workflows/ci.yml/badge.svg)](https://github.com/hasansezertasan/htmx_examples_with_starlette/actions/workflows/ci.yml)
[![Coverage](https://img.shields.io/codecov/c/github/hasansezertasan/htmx_examples_with_starlette)](https://codecov.io/gh/hasansezertasan/htmx_examples_with_starlette)
[![License - MIT](https://img.shields.io/github/license/hasansezertasan/htmx_examples_with_starlette.svg)](https://opensource.org/licenses/MIT)
[![GitHub Stars](https://img.shields.io/github/stars/hasansezertasan/htmx_examples_with_starlette?style=social)](https://github.com/hasansezertasan/htmx_examples_with_starlette/stargazers)
[![Latest Commit](https://img.shields.io/github/last-commit/hasansezertasan/htmx_examples_with_starlette)](https://github.com/hasansezertasan/htmx_examples_with_starlette)

[![Checked with mypy](http://www.mypy-lang.org/static/mypy_badge.svg)](http://mypy-lang.org/)
[![linting - Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/charliermarsh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/hasansezertasan/htmx_examples_with_starlette/badge)](https://scorecard.dev/viewer/?uri=github.com/hasansezertasan/htmx_examples_with_starlette)
[![GitHub Tag](https://img.shields.io/github/tag/hasansezertasan/htmx_examples_with_starlette?include_prereleases=&sort=semver&color=black)](https://github.com/hasansezertasan/htmx_examples_with_starlette/releases/)

> The examples on the official HTMX site implemented using Starlette.

-----

## Table of Contents

<!-- toc -->

- [Running locally](#running-locally)
- [Support :heart:](#support-heart)
- [Motivation](#motivation)
- [Examples](#examples)
- [Author :person_with_crown:](#author-person_with_crown)
- [Contributing :heart:](#contributing-heart)
- [Development :toolbox:](#development-toolbox)
- [Releasing](#releasing)
- [Third Party](#third-party)
- [Credits](#credits)
- [License :scroll:](#license-scroll)
- [Changelog :memo:](#changelog-memo)

<!-- tocstop -->

## Running locally

[mise](https://mise.jdx.dev/) installs the tools from `.config/mise.toml`, and [uv](https://docs.astral.sh/uv/) manages the Python environment.

```console
git clone https://github.com/hasansezertasan/htmx_examples_with_starlette
cd htmx_examples_with_starlette
mise install
uv sync
mise run vendor
mise run run
```

`mise run vendor` copies the front-end files pinned in `package.json` into `src/htmx_examples_with_starlette/static/vendor`. The folder is git-ignored, and the app, the tests and the build need it. Then open <http://localhost:8000>.

Run `mise tasks` to see the other tasks, such as `test`, `style`, `prek` and `build`.

## Support :heart:

If you have any questions or need help, feel free to open an issue on the [GitHub repository][htmx_examples_with_starlette].

## Motivation

I want to learn and use HTMX.

Let's face it, many of us use FastAPI and ignore Starlette, which is the backend core of FastAPI. So let's experience the simplicity!

## Examples

Many of the examples from the official website are implemented.

I also added a few more examples to demonstrate the power of HTMX and explain some of the features.

Here are the examples:

- [ ] `hx-swap`: See different ways to swap content.
- [ ] SPA Approach - Dynamic Navigation

## Author :person_with_crown:

This project is maintained by [Hasan Sezer Taşan][author], It's me :wave:

## Contributing :heart:

Any contributions are welcome! Please follow the [Contributing Guidelines](./.github/CONTRIBUTING.md) to contribute to this project.

## Development :toolbox:

See the [Contributing Guidelines](./.github/CONTRIBUTING.md#your-first-code-contribution)
for local setup, the common development tasks (exposed via [mise](https://mise.jdx.dev)),
building and previewing the documentation, and the VS Code debugging configurations.

## Releasing

Versioning and releases are automated with [release-please](https://github.com/googleapis/release-please), driven by [Conventional Commit](https://www.conventionalcommits.org/en/v1.0.0/) PR titles squash-merged into `main`. release-please maintains a release PR that bumps the version and `CHANGELOG.md`; merging it tags the release and publishes it to GitHub Releases only (the wheel and sdist are attached; nothing is uploaded to PyPI). See the [Contributing Guidelines](./.github/CONTRIBUTING.md#releasing) for the commit conventions, and the [Repository setup](./REPOSITORY_SETUP.rst) guide for one-time configuration and optional post-launch integrations such as a social preview, downstream packaging, and Repology.

Pause merges that change `.github/workflows/`, including Renovate action-pin updates, from merging a release PR until the entire Release run finishes. Workflow differences between the release commit and current `main` can block tag or release creation with a 403 when using `GITHUB_TOKEN`. See [Release recovery](./REPOSITORY_SETUP.rst#keep-workflow-changes-out-of-an-active-release) for prevention and recovery steps.

For adopting this project's tooling into an existing package, or reconciling a
template update with existing project behavior, see the **Template updates** and
**Adopting into an existing project** sections of
[REPOSITORY_SETUP.rst](./REPOSITORY_SETUP.rst). They cover the baseline,
workflow and required-check overlap, custom tooling and documentation, and ask
for a decision before consequential cleanup. Work through the repository
settings and release steps in the same file.

## Third Party

This project uses the following third-party libraries:

- [Pico CSS](https://github.com/picocss/pico): A tiny CSS framework, used `..classless` version.
- [asgi-htmx](https://github.com/florimondmanca/asgi-htmx)
- ...

## Credits

Generated from [copier-pyproject](https://github.com/hasansezertasan/copier-pyproject).

## License :scroll:

This project is licensed under the [MIT License](https://spdx.org/licenses/MIT.html).

## Changelog :memo:

For a detailed list of changes, please refer to the [CHANGELOG](./CHANGELOG.md).

<!-- Refs -->
[author]: https://github.com/hasansezertasan
[htmx_examples_with_starlette]: https://github.com/hasansezertasan/htmx_examples_with_starlette
