# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
"""Tests for the modal PicoCSS example routes."""

from starlette.testclient import TestClient

from htmx_examples_with_starlette.main import app
from tests.conftest import HTMX_HEADERS


def test_index_renders_page(client: TestClient) -> None:
    """The index page has the button wired to the modal endpoint."""
    response = client.get("/modal-picocss/")
    assert response.status_code == 200
    assert "<title>Modal - PicoCSS</title>" in response.text
    assert "Open Modal" in response.text
    assert 'hx-target="#modal"' in response.text
    assert 'id="modal"' in response.text
    url = app.url_path_for("modal-picocss:modal")
    assert "modal.showModal()" in response.text
    assert f'hx-get="http://testserver{url}"' in response.text


def test_modal_returns_partial(client: TestClient) -> None:
    """The modal endpoint returns just the content fragment."""
    response = client.get("/modal-picocss/modal", headers=HTMX_HEADERS)
    assert response.status_code == 200
    assert "<h3>Modal title</h3>" in response.text
    assert "Modal body text goes here." in response.text
    assert "modal.close()" in response.text


def test_modal_without_htmx_header_is_same_partial(client: TestClient) -> None:
    """The modal endpoint does not branch on the htmx header."""
    plain = client.get("/modal-picocss/modal")
    htmx = client.get("/modal-picocss/modal", headers=HTMX_HEADERS)
    assert plain.status_code == 200
    assert plain.text == htmx.text
    assert "<html" not in plain.text


def test_route_names(client: TestClient) -> None:
    """The routes are reversible by name."""
    assert app.url_path_for("modal-picocss:index") == "/modal-picocss/"
    assert app.url_path_for("modal-picocss:modal") == "/modal-picocss/modal"


def test_methods_other_than_get_not_allowed(client: TestClient) -> None:
    """Both routes accept GET only."""
    assert client.post("/modal-picocss/").status_code == 405
    assert client.post("/modal-picocss/modal").status_code == 405
