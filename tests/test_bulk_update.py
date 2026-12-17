# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
"""Tests for the bulk update example."""

from starlette.testclient import TestClient

from htmx_examples_with_starlette.routers import bulk_update
from tests.conftest import HTMX_HEADERS

URL = "/bulk-update/users"


def _checkbox(html: str, email: str) -> str:
    """Return the checkbox input markup for a user."""
    return html.split(f'name="active:{email}"')[1].split(">", maxsplit=1)[0]


def test_index_redirects_to_users(client: TestClient) -> None:
    """The index route redirects to the users page."""
    response = client.get("/bulk-update/", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"].endswith(URL)


def test_users_page_lists_all_users(client: TestClient) -> None:
    """A plain GET renders every user with a checkbox."""
    response = client.get(URL)
    assert response.status_code == 200
    assert "<title>Bulk Update</title>" in response.text
    assert f'hx-post="http://testserver{URL}"' in response.text
    for email, user in bulk_update.data.items():
        assert user["name"] in response.text
        assert f'name="active:{email}"' in response.text


def test_users_page_checks_active_users_only(client: TestClient) -> None:
    """Only active users have their checkbox checked."""
    response = client.get(URL)
    assert response.text.count("checked") == 3
    assert "checked" not in _checkbox(response.text, "kim@yee.org")


def test_htmx_get_still_renders_full_page(client: TestClient) -> None:
    """An htmx GET is not special-cased and renders the full page."""
    response = client.get(URL, headers=HTMX_HEADERS)
    assert response.status_code == 200
    assert "<form" in response.text
    assert 'id="toast"' in response.text


def test_htmx_post_updates_statuses(client: TestClient) -> None:
    """Checked users become active and the others become inactive."""
    response = client.post(
        URL,
        headers=HTMX_HEADERS,
        data={"active:kim@yee.org": "on", "active:joe@smith.org": "on"},
    )
    assert response.status_code == 200
    assert 'id="toast"' in response.text
    assert "Activated 2 and deactivated 2 users" in response.text
    assert bulk_update.data["kim@yee.org"]["status"] == "active"
    assert bulk_update.data["joe@smith.org"]["status"] == "active"
    assert bulk_update.data["angie@macdowell.org"]["status"] == "inactive"
    assert bulk_update.data["fuqua@tarkenton.org"]["status"] == "inactive"


def test_htmx_post_change_is_visible_on_next_get(client: TestClient) -> None:
    """The saved statuses are rendered by a later GET."""
    client.post(URL, headers=HTMX_HEADERS, data={"active:kim@yee.org": "on"})
    page = client.get(URL).text
    assert page.count("checked") == 1
    assert "checked" in _checkbox(page, "kim@yee.org")


def test_htmx_post_without_checkboxes_deactivates_everyone(client: TestClient) -> None:
    """An empty submission deactivates all users."""
    response = client.post(URL, headers=HTMX_HEADERS, data={})
    assert "Activated 0 and deactivated 4 users" in response.text
    assert {user["status"] for user in bulk_update.data.values()} == {"inactive"}


def test_htmx_post_activates_everyone(client: TestClient) -> None:
    """Submitting every checkbox activates all users."""
    form = {f"active:{email}": "on" for email in bulk_update.data}
    response = client.post(URL, headers=HTMX_HEADERS, data=form)
    assert "Activated 4 and deactivated 0 users" in response.text
    assert {user["status"] for user in bulk_update.data.values()} == {"active"}


def test_htmx_post_ignores_unrelated_and_unknown_fields(client: TestClient) -> None:
    """Unrelated fields and unknown users are left out of the count."""
    response = client.post(
        URL,
        headers=HTMX_HEADERS,
        data={"other": "x", "active:nobody@nowhere.org": "on"},
    )
    assert "Activated 0 and deactivated 4 users" in response.text
    assert "nobody@nowhere.org" not in bulk_update.data
    assert {user["status"] for user in bulk_update.data.values()} == {"inactive"}


def test_plain_post_does_not_change_state(client: TestClient) -> None:
    """A POST without the htmx header renders the page and saves nothing."""
    before = {key: dict(value) for key, value in bulk_update.data.items()}
    response = client.post(URL, data={"active:kim@yee.org": "on"})
    assert response.status_code == 200
    assert "<form" in response.text
    assert "Activated" not in response.text
    assert bulk_update.data == before


def test_index_rejects_post(client: TestClient) -> None:
    """The index route only accepts GET."""
    assert client.post("/bulk-update/").status_code == 405


def test_users_rejects_put(client: TestClient) -> None:
    """The users route only accepts GET and POST."""
    assert client.put(URL).status_code == 405
