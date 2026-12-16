# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
"""Tests for the confirm-javascript example."""

from starlette.testclient import TestClient

from tests.conftest import HTMX_HEADERS

PREFIX = "/confirm-javascript"


def test_index_renders_page(client: TestClient) -> None:
    """The index page renders the button that calls the confirmed route."""
    response = client.get(f"{PREFIX}/")
    assert response.status_code == 200
    assert "<title>Confirm - Vanilla JS, hx-confirm</title>" in response.text
    assert 'hx-get="http://testserver/confirm-javascript/confirmed"' in response.text
    assert 'hx-confirm="Some confirm text here"' in response.text
    assert "htmx:confirm" in response.text


def test_index_with_htmx_header_renders_same_page(client: TestClient) -> None:
    """The index route does not special-case htmx requests."""
    response = client.get(f"{PREFIX}/", headers=HTMX_HEADERS)
    assert response.status_code == 200
    assert "<title>Confirm - Vanilla JS, hx-confirm</title>" in response.text


def test_confirmed_returns_plain_text(client: TestClient) -> None:
    """The confirmed route returns a plain text message."""
    response = client.get(f"{PREFIX}/confirmed", headers=HTMX_HEADERS)
    assert response.status_code == 200
    assert response.text == "I'm clicked!"
    assert response.headers["content-type"].startswith("text/plain")


def test_confirmed_without_htmx_header(client: TestClient) -> None:
    """The confirmed route returns the same message without htmx."""
    response = client.get(f"{PREFIX}/confirmed")
    assert response.status_code == 200
    assert response.text == "I'm clicked!"


def test_routes_reject_post(client: TestClient) -> None:
    """Both routes only accept GET."""
    assert client.post(f"{PREFIX}/").status_code == 405
    assert client.post(f"{PREFIX}/confirmed").status_code == 405


def test_unknown_route_is_not_found(client: TestClient) -> None:
    """Routes other than index and confirmed do not exist."""
    assert client.get(f"{PREFIX}/nope").status_code == 404
