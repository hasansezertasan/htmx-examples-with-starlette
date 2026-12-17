# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
"""Tests for the click to load example."""

import re

from starlette.testclient import TestClient

from tests.conftest import HTMX_HEADERS

PAGE = "/click-to-load/contacts"


def _rows(html: str) -> int:
    """Count the generated contact rows in a response."""
    return html.count("Agent Smith")


def test_index_redirects_to_first_page(client: TestClient) -> None:
    """The index route redirects to page 1."""
    response = client.get("/click-to-load/", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"].endswith(f"{PAGE}/1")


def test_plain_get_renders_full_page(client: TestClient) -> None:
    """A plain GET renders the page shell with 10 contacts."""
    response = client.get(f"{PAGE}/1")
    assert response.status_code == 200
    assert "<title>Click to Load</title>" in response.text
    assert 'id="tbody"' in response.text
    assert _rows(response.text) == 10


def test_htmx_get_renders_partial_only(client: TestClient) -> None:
    """An htmx GET renders only the rows and the load-more button."""
    response = client.get(f"{PAGE}/1", headers=HTMX_HEADERS)
    assert response.status_code == 200
    assert "<title>" not in response.text
    assert "<table" not in response.text
    assert _rows(response.text) == 10


def test_load_more_button_points_to_next_page(client: TestClient) -> None:
    """The load more button requests page + 1 and replaces itself."""
    response = client.get(f"{PAGE}/1", headers=HTMX_HEADERS)
    assert 'id="replaceMe"' in response.text
    assert f'hx-get="http://testserver{PAGE}/2"' in response.text
    assert 'hx-target="#replaceMe"' in response.text
    assert 'hx-swap="outerHTML"' in response.text


def test_next_page_number_follows_requested_page(client: TestClient) -> None:
    """The next-page link is derived from the page in the url."""
    full = client.get(f"{PAGE}/7")
    partial = client.get(f"{PAGE}/41", headers=HTMX_HEADERS)
    assert f"{PAGE}/8" in full.text
    assert f"{PAGE}/42" in partial.text


def test_contacts_have_expected_shape(client: TestClient) -> None:
    """Each contact has a generated email and a 17 character id."""
    response = client.get(f"{PAGE}/1", headers=HTMX_HEADERS)
    emails = re.findall(r"void\d{4}@example\.com", response.text)
    ids = re.findall(r"<td>([A-G0-9]{17})</td>", response.text)
    assert len(emails) == 10
    assert len(ids) == 10


def test_every_request_generates_new_contacts(client: TestClient) -> None:
    """Contacts are random, so two requests differ in their ids."""
    first = client.get(f"{PAGE}/1", headers=HTMX_HEADERS).text
    second = client.get(f"{PAGE}/1", headers=HTMX_HEADERS).text
    assert set(re.findall(r"<td>([A-G0-9]{17})</td>", first)) != set(
        re.findall(r"<td>([A-G0-9]{17})</td>", second)
    )


def test_loading_indicator_uses_static_image(client: TestClient) -> None:
    """The button includes the htmx loading indicator image."""
    response = client.get(f"{PAGE}/1", headers=HTMX_HEADERS)
    assert "htmx-indicator" in response.text
    assert "img/bars.svg" in response.text


def test_non_integer_page_is_not_found(client: TestClient) -> None:
    """Page numbers must be integers."""
    assert client.get(f"{PAGE}/abc").status_code == 404


def test_contacts_without_page_is_not_found(client: TestClient) -> None:
    """The page number is required."""
    assert client.get(f"{PAGE}/").status_code == 404


def test_contacts_rejects_post(client: TestClient) -> None:
    """The contacts route only accepts GET."""
    assert client.post(f"{PAGE}/1").status_code == 405


def test_index_rejects_post(client: TestClient) -> None:
    """The index route only accepts GET."""
    assert client.post("/click-to-load/").status_code == 405
