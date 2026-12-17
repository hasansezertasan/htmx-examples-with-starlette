# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
"""Tests for the lazy load example routes."""

import types

import pytest
from starlette.testclient import TestClient

from htmx_examples_with_starlette.main import app
from htmx_examples_with_starlette.routers import lazy_load
from tests.conftest import HTMX_HEADERS


def test_index_renders_page(client: TestClient) -> None:
    """The index page loads the graph lazily on page load."""
    response = client.get("/lazy-load/")
    assert response.status_code == 200
    assert "<title>Lazy Load</title>" in response.text
    assert 'hx-trigger="load"' in response.text
    url = app.url_path_for("lazy-load:graph")
    assert f'hx-get="http://testserver{url}"' in response.text
    assert "/static/img/bars.svg" in response.text
    assert "tokyo.png" not in response.text


def test_graph_returns_image_partial(client: TestClient) -> None:
    """The graph endpoint returns only the image fragment."""
    response = client.get("/lazy-load/graph", headers=HTMX_HEADERS)
    assert response.status_code == 200
    assert 'alt="Tokyo Climate"' in response.text
    assert "/static/img/tokyo.png" in response.text
    assert "<html" not in response.text


def test_graph_without_htmx_header_is_same_partial(client: TestClient) -> None:
    """The graph endpoint does not branch on the htmx header."""
    plain = client.get("/lazy-load/graph")
    htmx = client.get("/lazy-load/graph", headers=HTMX_HEADERS)
    assert plain.status_code == 200
    assert plain.text == htmx.text


def test_graph_image_is_served(client: TestClient) -> None:
    """The image referenced by the partial exists as a static file."""
    assert client.get("/static/img/tokyo.png").status_code == 200
    assert client.get("/static/img/bars.svg").status_code == 200


def test_graph_waits_before_responding(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The graph endpoint simulates latency of 1 to 3 seconds."""
    delays: list[float] = []

    async def record(seconds: float) -> None:
        delays.append(seconds)

    monkeypatch.setattr(lazy_load, "asyncio", types.SimpleNamespace(sleep=record))
    assert client.get("/lazy-load/graph").status_code == 200
    assert len(delays) == 1
    assert 1 <= delays[0] <= 3


def test_route_names(client: TestClient) -> None:
    """The routes are reversible by name."""
    assert app.url_path_for("lazy-load:index") == "/lazy-load/"
    assert app.url_path_for("lazy-load:graph") == "/lazy-load/graph"


def test_methods_other_than_get_not_allowed(client: TestClient) -> None:
    """Both routes accept GET only."""
    assert client.post("/lazy-load/").status_code == 405
    assert client.post("/lazy-load/graph").status_code == 405
