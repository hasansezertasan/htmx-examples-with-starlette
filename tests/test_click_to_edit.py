# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
"""Tests for the click to edit example."""

import pytest
from starlette.testclient import TestClient

from app.routers import click_to_edit
from tests.conftest import HTMX_HEADERS

CONTACT = "/click-to-edit/contact/0"
EDIT = "/click-to-edit/contact/0/edit"
NEW_VALUES = {
    "first_name": "Jane",
    "last_name": "Doe",
    "email": "jane@doe.org",
}


def test_index_redirects_to_first_contact(client: TestClient) -> None:
    """The index route redirects to contact 0."""
    response = client.get("/click-to-edit/", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"].endswith(CONTACT)


def test_contact_plain_get_renders_full_page(client: TestClient) -> None:
    """A plain GET renders the full page with the contact values."""
    response = client.get(CONTACT)
    assert response.status_code == 200
    assert "<title>Click to Edit</title>" in response.text
    assert 'value="Joe"' in response.text
    assert 'value="Blow"' in response.text
    assert 'value="joe@blow.com"' in response.text
    assert "disabled" in response.text


def test_contact_htmx_get_renders_partial_only(client: TestClient) -> None:
    """An htmx GET renders only the read-only partial."""
    response = client.get(CONTACT, headers=HTMX_HEADERS)
    assert response.status_code == 200
    assert "<title>" not in response.text
    assert 'value="Joe"' in response.text
    assert 'hx-get="http://testserver/click-to-edit/contact/0/edit"' in response.text


def test_edit_returns_form(client: TestClient) -> None:
    """The edit route returns an editable form."""
    response = client.get(EDIT, headers=HTMX_HEADERS)
    assert response.status_code == 200
    assert 'hx-put="http://testserver/click-to-edit/contact/0"' in response.text
    assert 'value="Joe"' in response.text
    assert "disabled" not in response.text
    assert 'type="submit"' in response.text


def test_edit_without_htmx_header_still_returns_form(client: TestClient) -> None:
    """The edit route does not depend on the htmx header."""
    response = client.get(EDIT)
    assert response.status_code == 200
    assert "<title>" not in response.text
    assert "hx-put" in response.text


def test_put_with_htmx_saves_and_returns_partial(client: TestClient) -> None:
    """A htmx PUT updates the contact and returns the read-only partial."""
    response = client.put(CONTACT, headers=HTMX_HEADERS, data=NEW_VALUES)
    assert response.status_code == 200
    assert "<title>" not in response.text
    assert 'value="Jane"' in response.text
    assert 'value="jane@doe.org"' in response.text
    assert click_to_edit.data[0] == NEW_VALUES


def test_put_change_is_visible_on_later_get(client: TestClient) -> None:
    """Saved values appear on later GETs, plain and htmx, and in the form."""
    client.put(CONTACT, headers=HTMX_HEADERS, data=NEW_VALUES)
    assert 'value="Doe"' in client.get(CONTACT).text
    assert 'value="Doe"' in client.get(CONTACT, headers=HTMX_HEADERS).text
    assert 'value="Doe"' in client.get(EDIT).text


def test_put_without_htmx_saves_and_renders_full_page(client: TestClient) -> None:
    """A plain PUT also saves, and renders the full page."""
    response = client.put(CONTACT, data=NEW_VALUES)
    assert response.status_code == 200
    assert "<title>Click to Edit</title>" in response.text
    assert click_to_edit.data[0]["first_name"] == "Jane"


def test_put_with_partial_form_keeps_other_fields(client: TestClient) -> None:
    """Fields missing from the form keep their previous value."""
    response = client.put(CONTACT, headers=HTMX_HEADERS, data={"first_name": "Ann"})
    assert response.status_code == 200
    assert click_to_edit.data[0] == {
        "first_name": "Ann",
        "last_name": "Blow",
        "email": "joe@blow.com",
    }


def test_put_with_empty_form_changes_nothing(client: TestClient) -> None:
    """An empty PUT leaves the contact untouched."""
    before = dict(click_to_edit.data[0])
    response = client.put(CONTACT, headers=HTMX_HEADERS)
    assert response.status_code == 200
    assert click_to_edit.data[0] == before


def test_contact_rejects_post_and_delete(client: TestClient) -> None:
    """The contact route accepts only GET and PUT."""
    assert client.post(CONTACT).status_code == 405
    assert client.delete(CONTACT).status_code == 405


def test_edit_rejects_put(client: TestClient) -> None:
    """The edit route accepts only GET."""
    assert client.put(EDIT).status_code == 405


def test_non_integer_id_is_not_found(client: TestClient) -> None:
    """Path ids must be integers."""
    assert client.get("/click-to-edit/contact/abc").status_code == 404
    assert client.get("/click-to-edit/contact/abc/edit").status_code == 404


@pytest.mark.xfail(
    strict=True,
    reason="unknown contact id raises IndexError (500) instead of returning 404",
)
def test_unknown_contact_id_returns_404(client: TestClient) -> None:
    """An unknown contact id should be reported as not found."""
    assert client.get("/click-to-edit/contact/99").status_code == 404


@pytest.mark.xfail(
    strict=True,
    reason="unknown contact id raises IndexError (500) instead of returning 404",
)
def test_unknown_contact_id_edit_returns_404(client: TestClient) -> None:
    """Editing an unknown contact id should be reported as not found."""
    assert client.get("/click-to-edit/contact/99/edit").status_code == 404


@pytest.mark.xfail(
    strict=True,
    reason="unknown contact id raises IndexError (500) instead of returning 404",
)
def test_unknown_contact_id_put_returns_404(client: TestClient) -> None:
    """Saving an unknown contact id should be reported as not found."""
    response = client.put("/click-to-edit/contact/99", data=NEW_VALUES)
    assert response.status_code == 404
