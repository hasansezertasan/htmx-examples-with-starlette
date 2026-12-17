# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
"""Tests for the infinite scroll example routes."""

import re
import types

import pytest
from starlette.testclient import TestClient

from htmx_examples_with_starlette.main import app
from htmx_examples_with_starlette.routers import infinite_scroll
from tests.conftest import HTMX_HEADERS

ROW_RE = re.compile(r"<tr[ >]")
EMAIL_RE = re.compile(r"void\d{4}@example\.com")


def test_generate_contact_shape() -> None:
    """A generated contact has the expected fields and formats."""
    contact = infinite_scroll.generate_contact()
    assert contact["name"] == "Agent Smith"
    assert contact["status"] == "inactive"
    assert EMAIL_RE.fullmatch(contact["email"])
    assert re.fullmatch(r"[A-G0-9]{17}", contact["id"])


def test_index_redirects_to_first_page(client: TestClient) -> None:
    """The index redirects to page 1 of the contacts."""
    response = client.get("/infinite-scroll/", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == (
        "http://testserver/infinite-scroll/contacts/1"
    )


def test_index_redirect_is_followed(client: TestClient) -> None:
    """Following the redirect renders the full page."""
    response = client.get("/infinite-scroll/")
    assert response.status_code == 200
    assert str(response.url).endswith("/infinite-scroll/contacts/1")
    assert "<title>Infinite Scroll</title>" in response.text


def test_contacts_plain_request_renders_full_page(client: TestClient) -> None:
    """A plain request returns the full page with the table and 10 rows."""
    response = client.get("/infinite-scroll/contacts/1")
    assert response.status_code == 200
    assert "<html" in response.text
    assert "<thead>" in response.text
    assert 'id="tbody"' in response.text
    assert "Agent Smith" in response.text
    assert len(EMAIL_RE.findall(response.text)) == 10


def test_contacts_htmx_request_renders_partial(client: TestClient) -> None:
    """An htmx request returns only the rows, without the page chrome."""
    response = client.get("/infinite-scroll/contacts/1", headers=HTMX_HEADERS)
    assert response.status_code == 200
    assert "<html" not in response.text
    assert "<thead>" not in response.text
    assert len(ROW_RE.findall(response.text)) == 10
    assert len(EMAIL_RE.findall(response.text)) == 10


def test_last_row_triggers_next_page(client: TestClient) -> None:
    """Only the last row carries the revealed trigger to the next page."""
    response = client.get("/infinite-scroll/contacts/1", headers=HTMX_HEADERS)
    assert response.text.count('hx-trigger="revealed"') == 1
    assert response.text.count("hx-get=") == 1
    assert 'hx-get="http://testserver/infinite-scroll/contacts/2"' in response.text
    assert 'hx-swap="afterend"' in response.text
    assert response.text.rindex("hx-get=") > response.text.index("<td>Agent Smith")


@pytest.mark.parametrize("page", [1, 2, 5, 99, 0])
def test_next_page_link_follows_page(client: TestClient, page: int) -> None:
    """The next-page link always points to page + 1."""
    response = client.get(f"/infinite-scroll/contacts/{page}", headers=HTMX_HEADERS)
    assert response.status_code == 200
    expected = app.url_path_for("infinite-scroll:contacts", page=page + 1)
    assert f'hx-get="http://testserver{expected}"' in response.text


def test_next_page_link_in_full_page(client: TestClient) -> None:
    """The full page also embeds the link to the next page."""
    response = client.get("/infinite-scroll/contacts/3")
    assert 'hx-get="http://testserver/infinite-scroll/contacts/4"' in response.text


def test_pages_have_different_contacts(client: TestClient) -> None:
    """Each request generates fresh random contacts."""
    first = client.get("/infinite-scroll/contacts/1", headers=HTMX_HEADERS)
    second = client.get("/infinite-scroll/contacts/2", headers=HTMX_HEADERS)
    assert EMAIL_RE.findall(first.text) != EMAIL_RE.findall(second.text)


def test_non_integer_page_is_not_found(client: TestClient) -> None:
    """A non-integer page does not match the route."""
    assert client.get("/infinite-scroll/contacts/abc").status_code == 404
    assert client.get("/infinite-scroll/contacts/-1").status_code == 404


def test_htmx_request_simulates_latency(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Only htmx requests wait, between 0 and 3 seconds."""
    delays: list[float] = []

    async def record(seconds: float) -> None:
        delays.append(seconds)

    monkeypatch.setattr(infinite_scroll, "asyncio", types.SimpleNamespace(sleep=record))
    client.get("/infinite-scroll/contacts/1")
    assert delays == []
    client.get("/infinite-scroll/contacts/1", headers=HTMX_HEADERS)
    assert len(delays) == 1
    assert 0 <= delays[0] <= 3


def test_route_names(client: TestClient) -> None:
    """The routes are reversible by name."""
    assert app.url_path_for("infinite-scroll:index") == "/infinite-scroll/"
    assert (
        app.url_path_for("infinite-scroll:contacts", page=7)
        == "/infinite-scroll/contacts/7"
    )


def test_methods_other_than_get_not_allowed(client: TestClient) -> None:
    """Both routes accept GET only."""
    assert client.post("/infinite-scroll/").status_code == 405
    assert client.post("/infinite-scroll/contacts/1").status_code == 405
