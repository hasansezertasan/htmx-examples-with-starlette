# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
"""Tests for the popover PicoCSS example routes."""

from starlette.testclient import TestClient

from htmx_examples_with_starlette.main import app
from tests.conftest import HTMX_HEADERS


def test_index_renders_page(client: TestClient) -> None:
    """The index page has the button wired to the popover endpoint."""
    response = client.get("/popover-picocss/")
    assert response.status_code == 200
    assert "<title>Popover - PicoCSS</title>" in response.text
    assert "Open Popover" in response.text
    assert 'hx-target="#popover"' in response.text
    assert 'id="popover"' in response.text
    url = app.url_path_for("popover-picocss:popover")
    assert f'hx-get="http://testserver{url}"' in response.text


def test_popover_returns_partial(client: TestClient) -> None:
    """The popover endpoint returns just the content fragment."""
    response = client.get("/popover-picocss/popover", headers=HTMX_HEADERS)
    assert response.status_code == 200
    assert response.text.strip() == "<p>Greetings, one and all!</p>"


def test_popover_without_htmx_header_is_same_partial(client: TestClient) -> None:
    """The popover endpoint does not branch on the htmx header."""
    plain = client.get("/popover-picocss/popover")
    htmx = client.get("/popover-picocss/popover", headers=HTMX_HEADERS)
    assert plain.status_code == 200
    assert plain.text == htmx.text
    assert "<html" not in plain.text


def test_route_names(client: TestClient) -> None:
    """The routes are reversible by name."""
    assert app.url_path_for("popover-picocss:index") == "/popover-picocss/"
    assert app.url_path_for("popover-picocss:popover") == "/popover-picocss/popover"


def test_methods_other_than_get_not_allowed(client: TestClient) -> None:
    """Both routes accept GET only."""
    assert client.post("/popover-picocss/").status_code == 405
    assert client.post("/popover-picocss/popover").status_code == 405
