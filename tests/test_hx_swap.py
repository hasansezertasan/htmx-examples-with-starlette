# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
"""Tests for the six `hx-swap` examples, parametrized over the routers."""

import re
from dataclasses import dataclass

import pytest
from starlette.testclient import TestClient

from tests.conftest import HTMX_HEADERS


@dataclass(frozen=True)
class SwapExample:
    """Describe one `hx-swap` example."""

    name: str
    swap: str
    partial_tag: str


EXAMPLES = [
    SwapExample("hx-swap-afterbegin", "afterbegin", "li"),
    SwapExample("hx-swap-afterend", "afterend", "li"),
    SwapExample("hx-swap-beforebegin", "beforebegin", "li"),
    SwapExample("hx-swap-beforeend", "beforeend", "li"),
    SwapExample("hx-swap-inner-html", "innerHTML", "span"),
    SwapExample("hx-swap-outer-html", "outerHTML", "article"),
]

examples = pytest.mark.parametrize("example", EXAMPLES, ids=lambda e: e.name)


@examples
def test_index_demonstrates_swap(client: TestClient, example: SwapExample) -> None:
    """The index page uses the `hx-swap` value the example is about."""
    response = client.get(f"/{example.name}/")
    assert response.status_code == 200
    assert f'hx-swap="{example.swap}"' in response.text
    assert f"/{example.name}/content" in response.text
    assert "Click Me" in response.text


@examples
def test_index_ignores_htmx_header(client: TestClient, example: SwapExample) -> None:
    """The index returns the same full page for plain and htmx requests."""
    plain = client.get(f"/{example.name}/")
    htmx = client.get(f"/{example.name}/", headers=HTMX_HEADERS)
    assert htmx.status_code == 200
    assert htmx.text == plain.text


@examples
def test_content_returns_partial(client: TestClient, example: SwapExample) -> None:
    """The partial endpoint returns only the swapped fragment."""
    response = client.get(f"/{example.name}/content", headers=HTMX_HEADERS)
    assert response.status_code == 200
    assert "<html" not in response.text
    assert re.search(rf"<{example.partial_tag}\b", response.text)
    match = re.search(r"Random Number: (\d+)", response.text)
    assert match is not None
    assert 1 <= int(match.group(1)) <= 100


@examples
def test_content_without_htmx_header(client: TestClient, example: SwapExample) -> None:
    """The partial endpoint returns the fragment for plain requests too."""
    response = client.get(f"/{example.name}/content")
    assert response.status_code == 200
    assert "Random Number:" in response.text


@examples
def test_content_uses_random_number(
    client: TestClient, monkeypatch: pytest.MonkeyPatch, example: SwapExample
) -> None:
    """The partial renders the number picked by the handler."""
    module = __import__(
        f"htmx_examples_with_starlette.routers.{example.name.replace('-', '_')}",
        fromlist=["random"],
    )
    monkeypatch.setattr(module.random, "randint", lambda _a, _b: 42)
    response = client.get(f"/{example.name}/content")
    assert "Random Number: 42" in response.text


@examples
def test_outer_html_partial_keeps_trigger(
    client: TestClient, example: SwapExample
) -> None:
    """Only `outerHTML` must return the element again so it can be clicked more."""
    response = client.get(f"/{example.name}/content")
    has_swap = 'hx-swap="outerHTML"' in response.text
    assert has_swap is (example.swap == "outerHTML")


@examples
@pytest.mark.parametrize("method", ["post", "put", "delete", "patch"])
def test_content_rejects_other_methods(
    client: TestClient, example: SwapExample, method: str
) -> None:
    """The partial endpoint only accepts GET."""
    response = getattr(client, method)(f"/{example.name}/content")
    assert response.status_code == 405
    assert "GET" in response.headers["allow"]


@examples
def test_unknown_path_is_404(client: TestClient, example: SwapExample) -> None:
    """Paths the router does not define are not found."""
    assert client.get(f"/{example.name}/missing").status_code == 404
