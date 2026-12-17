# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
"""Tests for the delete row example."""

import re

from starlette.testclient import TestClient

from htmx_examples_with_starlette.routers import delete_row
from tests.conftest import HTMX_HEADERS


def test_index_redirects_to_contact(client: TestClient) -> None:
    """The index route redirects to the contact page."""
    response = client.get("/delete-row/", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"].endswith("/delete-row/contact/0")


def test_contact_page_lists_all_rows(client: TestClient) -> None:
    """A plain GET renders the table with every item."""
    response = client.get("/delete-row/contact/0")
    assert response.status_code == 200
    assert "<title>Delete Row</title>" in response.text
    for item in delete_row.items:
        assert item["name"] in response.text
        assert item["email"] in response.text
        assert item["status"] in response.text
    assert response.text.count("hx-delete=") == 4


def test_table_body_has_confirm_and_swap_attributes(client: TestClient) -> None:
    """The tbody configures confirmation and row removal."""
    response = client.get("/delete-row/contact/0")
    assert 'hx-confirm="Are you sure?"' in response.text
    assert 'hx-target="closest tr"' in response.text
    assert "outerHTML swap:1s" in response.text


def test_htmx_get_renders_full_page(client: TestClient) -> None:
    """An htmx GET is not special-cased."""
    response = client.get("/delete-row/contact/0", headers=HTMX_HEADERS)
    assert response.status_code == 200
    assert "<table" in response.text


def test_htmx_delete_removes_row(client: TestClient) -> None:
    """An htmx DELETE removes the item and returns an empty 200."""
    response = client.delete("/delete-row/contact/0", headers=HTMX_HEADERS)
    assert response.status_code == 200
    assert not response.text
    assert [item["name"] for item in delete_row.items] == [
        "Angie MacDowell",
        "Fuqua Tarkenton",
        "Kim Yee",
    ]


def test_deleted_row_is_gone_from_later_get(client: TestClient) -> None:
    """The page no longer shows a deleted row."""
    client.delete("/delete-row/contact/0", headers=HTMX_HEADERS)
    page = client.get("/delete-row/contact/0").text
    assert "Joe Smith" not in page
    assert "Angie MacDowell" in page
    assert page.count("hx-delete=") == 3


def test_delete_last_index(client: TestClient) -> None:
    """The last zero-based index removes the last item."""
    client.delete("/delete-row/contact/3", headers=HTMX_HEADERS)
    assert [item["name"] for item in delete_row.items][-1] == "Fuqua Tarkenton"
    assert len(delete_row.items) == 3


def test_plain_delete_does_not_remove_row(client: TestClient) -> None:
    """A DELETE without the htmx header only renders the page."""
    response = client.delete("/delete-row/contact/0")
    assert response.status_code == 200
    assert "<table" in response.text
    assert len(delete_row.items) == 4


def test_contact_rejects_post(client: TestClient) -> None:
    """The contact route accepts only GET and DELETE."""
    assert client.post("/delete-row/contact/0").status_code == 405


def test_non_integer_id_is_not_found(client: TestClient) -> None:
    """Path ids must be integers."""
    response = client.delete("/delete-row/contact/abc", headers=HTMX_HEADERS)
    assert response.status_code == 404


def test_delete_unknown_id_returns_404(client: TestClient) -> None:
    """Deleting an unknown row is reported as not found."""
    response = client.delete("/delete-row/contact/99", headers=HTMX_HEADERS)
    assert response.status_code == 404


def test_first_rendered_delete_button_deletes_first_row(client: TestClient) -> None:
    """The delete button of the first row deletes the first row."""
    page = client.get("/delete-row/contact/0").text
    match = re.search(r'hx-delete="http://testserver([^"]+)"', page)
    assert match is not None
    url = match.group(1)
    client.delete(url, headers=HTMX_HEADERS)
    assert delete_row.items[0]["name"] == "Angie MacDowell"
    assert len(delete_row.items) == 3


def test_last_rendered_delete_button_deletes_last_row(client: TestClient) -> None:
    """The delete button of the last row deletes the last row."""
    page = client.get("/delete-row/contact/0").text
    url = re.findall(r'hx-delete="http://testserver([^"]+)"', page)[-1]
    response = client.delete(url, headers=HTMX_HEADERS)
    assert response.status_code == 200
    assert "Kim Yee" not in [item["name"] for item in delete_row.items]


def test_rendered_delete_buttons_keep_working_after_a_delete(
    client: TestClient,
) -> None:
    """Each button still deletes its own row after earlier rows are gone."""
    page = client.get("/delete-row/contact/0").text
    urls = re.findall(r'hx-delete="http://testserver([^"]+)"', page)
    for url in urls[:2]:
        assert client.delete(url, headers=HTMX_HEADERS).status_code == 200
    assert client.delete(urls[-1], headers=HTMX_HEADERS).status_code == 200
    assert [item["name"] for item in delete_row.items] == ["Fuqua Tarkenton"]


def test_deleting_the_same_row_twice(client: TestClient) -> None:
    """A second delete of a row, as from a stale page, is a 404 and changes nothing."""
    assert (
        client.delete("/delete-row/contact/0", headers=HTMX_HEADERS).status_code == 200
    )
    assert (
        client.delete("/delete-row/contact/0", headers=HTMX_HEADERS).status_code == 404
    )
    assert len(delete_row.items) == 3
