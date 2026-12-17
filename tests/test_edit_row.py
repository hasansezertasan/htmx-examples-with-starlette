# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
"""Tests for the edit row example."""

import pytest
from starlette.testclient import TestClient

from htmx_examples_with_starlette.routers import edit_row
from tests.conftest import HTMX_HEADERS

PREFIX = "/edit-row"
UNKNOWN_ID = 999


def test_index_redirects_to_contacts(client: TestClient) -> None:
    """The index redirects to the contacts table."""
    response = client.get(f"{PREFIX}/", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"].endswith(f"{PREFIX}/contacts")


def test_index_redirect_is_followed(client: TestClient) -> None:
    """Following the index redirect lands on the table page."""
    response = client.get(f"{PREFIX}/")
    assert response.status_code == 200
    assert response.url.path == f"{PREFIX}/contacts"


def test_contacts_lists_every_item(client: TestClient) -> None:
    """The contacts page renders one row per contact with an edit button."""
    response = client.get(f"{PREFIX}/contacts")
    assert response.status_code == 200
    for item in edit_row.items:
        assert item["name"] in response.text
        assert item["email"] in response.text
        assert f"{PREFIX}/contact/{item['id']}/edit" in response.text
    assert response.text.count("<tr>") >= len(edit_row.items)
    assert 'hx-swap="outerHTML"' in response.text
    assert 'hx-target="closest tr"' in response.text


def test_contacts_ignores_htmx_header(client: TestClient) -> None:
    """The contacts page is the same full page for htmx requests."""
    plain = client.get(f"{PREFIX}/contacts")
    htmx = client.get(f"{PREFIX}/contacts", headers=HTMX_HEADERS)
    assert htmx.text == plain.text


@pytest.mark.parametrize("item", edit_row.items, ids=lambda i: str(i["id"]))
def test_contact_get_returns_read_only_row(
    client: TestClient, item: dict[str, object]
) -> None:
    """GET on a contact returns its read-only row partial."""
    response = client.get(f"{PREFIX}/contact/{item['id']}", headers=HTMX_HEADERS)
    assert response.status_code == 200
    assert "<html" not in response.text
    assert str(item["name"]) in response.text
    assert str(item["email"]) in response.text
    assert f"{PREFIX}/contact/{item['id']}/edit" in response.text
    assert "<input" not in response.text


def test_contact_get_does_not_change_data(client: TestClient) -> None:
    """GET on a contact ignores any form body and keeps the data."""
    before = [dict(item) for item in edit_row.items]
    client.request("GET", f"{PREFIX}/contact/1", data={"name": "Changed"})
    assert edit_row.items == before


def test_contact_put_updates_item(client: TestClient) -> None:
    """PUT saves the submitted fields and returns the updated row."""
    response = client.put(
        f"{PREFIX}/contact/1",
        data={"name": "New Name", "email": "new@example.org"},
        headers=HTMX_HEADERS,
    )
    assert response.status_code == 200
    assert "New Name" in response.text
    assert "new@example.org" in response.text
    assert "Angie MacDowell" not in response.text
    assert edit_row.items[1]["name"] == "New Name"
    assert edit_row.items[1]["email"] == "new@example.org"


def test_contact_put_is_visible_on_later_requests(client: TestClient) -> None:
    """A saved edit shows up in the table and in the edit form."""
    client.put(f"{PREFIX}/contact/0", data={"name": "Saved Joe"})
    assert "Saved Joe" in client.get(f"{PREFIX}/contacts").text
    assert "Saved Joe" in client.get(f"{PREFIX}/contact/0").text
    assert "Saved Joe" in client.get(f"{PREFIX}/contact/0/edit").text


def test_contact_put_keeps_other_items(client: TestClient) -> None:
    """Editing one contact leaves the others untouched."""
    before = [dict(item) for item in edit_row.items]
    client.put(f"{PREFIX}/contact/2", data={"name": "Only Me"})
    assert edit_row.items[2]["name"] == "Only Me"
    for index in (0, 1, 3):
        assert edit_row.items[index] == before[index]


def test_contact_put_partial_form_keeps_missing_fields(client: TestClient) -> None:
    """A form that lacks a field keeps that field's old value."""
    client.put(f"{PREFIX}/contact/3", data={"name": "Kim Updated"})
    assert edit_row.items[3]["name"] == "Kim Updated"
    assert edit_row.items[3]["email"] == "kim@yee.org"


def test_contact_put_empty_form_changes_nothing(client: TestClient) -> None:
    """A PUT without any field returns the unchanged row."""
    before = [dict(item) for item in edit_row.items]
    response = client.put(f"{PREFIX}/contact/0")
    assert response.status_code == 200
    assert "Joe Smith" in response.text
    assert edit_row.items == before


@pytest.mark.parametrize("item", edit_row.items, ids=lambda i: str(i["id"]))
def test_edit_returns_form(client: TestClient, item: dict[str, object]) -> None:
    """GET on the edit route returns a form prefilled with the contact."""
    response = client.get(f"{PREFIX}/contact/{item['id']}/edit", headers=HTMX_HEADERS)
    assert response.status_code == 200
    assert "<html" not in response.text
    assert f"value='{item['name']}'" in response.text
    assert f"value='{item['email']}'" in response.text
    assert "name='name'" in response.text
    assert "name='email'" in response.text
    assert f'hx-put="{_url(client, item["id"])}"' in response.text
    assert "Cancel" in response.text
    assert "Save" in response.text


def _url(client: TestClient, item_id: object) -> str:
    """Return the absolute contact URL the templates render."""
    return f"{client.base_url}{PREFIX}/contact/{item_id}"


def test_edit_without_htmx_header(client: TestClient) -> None:
    """The edit route returns the form partial for plain requests too."""
    response = client.get(f"{PREFIX}/contact/1/edit")
    assert response.status_code == 200
    assert 'class="editing"' in response.text


def test_edit_form_roundtrip(client: TestClient) -> None:
    """The form's PUT target accepts the fields the form submits."""
    form = client.get(f"{PREFIX}/contact/1/edit").text
    assert "name='name'" in form
    assert "name='email'" in form
    response = client.put(
        f"{PREFIX}/contact/1", data={"name": "Roundtrip", "email": "r@example.org"}
    )
    assert "Roundtrip" in response.text


@pytest.mark.parametrize("path", ["/contact/abc", "/contact/abc/edit", "/contact/"])
def test_non_integer_id_is_404(client: TestClient, path: str) -> None:
    """Ids must be integers for the routes to match."""
    assert client.get(f"{PREFIX}{path}").status_code == 404


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("post", "/contact/1"),
        ("delete", "/contact/1"),
        ("put", "/contact/1/edit"),
        ("post", "/contacts"),
        ("post", "/"),
    ],
)
def test_unsupported_methods_return_405(
    client: TestClient, method: str, path: str
) -> None:
    """Routes reject the HTTP methods they do not list."""
    response = getattr(client, method)(f"{PREFIX}{path}")
    assert response.status_code == 405


@pytest.mark.parametrize("method", ["get", "put"])
def test_contact_unknown_id_is_404(client: TestClient, method: str) -> None:
    """An unknown contact id is a 404, not a server error."""
    response = getattr(client, method)(f"{PREFIX}/contact/{UNKNOWN_ID}")
    assert response.status_code == 404


def test_edit_unknown_id_is_404(client: TestClient) -> None:
    """An unknown contact id on the edit route is a 404."""
    response = client.get(f"{PREFIX}/contact/{UNKNOWN_ID}/edit")
    assert response.status_code == 404


def test_contact_put_ignores_fields_outside_the_form(client: TestClient) -> None:
    """PUT only saves the fields the edit form has, so the id can't change."""
    client.put(
        f"{PREFIX}/contact/1",
        data={"id": "7", "name": "New Name", "status": "Hacked"},
        headers=HTMX_HEADERS,
    )
    assert edit_row.items[1]["id"] == 1
    assert edit_row.items[1]["name"] == "New Name"
    assert edit_row.items[1]["status"] == "Active"
