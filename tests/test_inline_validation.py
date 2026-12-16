# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
"""Tests for the inline validation example routes."""

import pytest
from starlette.testclient import TestClient

from app.main import app
from tests.conftest import HTMX_HEADERS

EMAIL_URL = "/inline-validation/contact/email"
REQUIRED = "Email is required."
INVALID = "Please enter a valid email address"
TAKEN = "That email is already taken"


def test_index_redirects_to_contact(client: TestClient) -> None:
    """The index redirects to the contact form."""
    response = client.get("/inline-validation/", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == (
        "http://testserver/inline-validation/contact/"
    )


def test_index_redirect_is_followed(client: TestClient) -> None:
    """Following the redirect renders the form page."""
    response = client.get("/inline-validation/")
    assert response.status_code == 200
    assert str(response.url).endswith("/inline-validation/contact/")
    assert "<title>Inline Validation</title>" in response.text


def test_contact_get_renders_form(client: TestClient) -> None:
    """The contact page renders the form wired to the email endpoint."""
    response = client.get("/inline-validation/contact/")
    assert response.status_code == 200
    assert 'name="email"' in response.text
    assert 'name="first_name"' in response.text
    assert 'name="last_name"' in response.text
    assert f'hx-post="http://testserver{EMAIL_URL}"' in response.text
    assert 'hx-post="http://testserver/inline-validation/contact/"' in response.text
    assert "aria-invalid" not in response.text


def test_contact_post_renders_form(client: TestClient) -> None:
    """Posting the form renders the same page, even for htmx requests."""
    response = client.post(
        "/inline-validation/contact/",
        data={"email": "a@b.co"},
        headers=HTMX_HEADERS,
    )
    assert response.status_code == 200
    assert "<title>Inline Validation</title>" in response.text


def test_contact_without_trailing_slash_redirects(client: TestClient) -> None:
    """The contact route is defined with a trailing slash."""
    response = client.get("/inline-validation/contact", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"].endswith("/inline-validation/contact/")


def test_email_empty(client: TestClient) -> None:
    """An empty email asks for a value."""
    response = client.post(EMAIL_URL, data={"email": ""}, headers=HTMX_HEADERS)
    assert response.status_code == 200
    assert REQUIRED in response.text
    assert 'aria-invalid="true"' in response.text
    assert "<html" not in response.text


@pytest.mark.parametrize(
    "value",
    ["plainaddress", "no-at-sign.com", "a@b", "@b.com", "a@.", "a@@b.com", " "],
)
def test_email_invalid_format(client: TestClient, value: str) -> None:
    """A malformed email is rejected and echoed back."""
    response = client.post(EMAIL_URL, data={"email": value}, headers=HTMX_HEADERS)
    assert response.status_code == 200
    assert INVALID in response.text
    assert REQUIRED not in response.text
    assert TAKEN not in response.text
    assert 'aria-invalid="true"' in response.text
    assert f'value="{value}"' in response.text


def test_email_accepted_address(client: TestClient) -> None:
    """test@test.com is the one accepted address, as in the htmx example."""
    response = client.post(
        EMAIL_URL, data={"email": "test@test.com"}, headers=HTMX_HEADERS
    )
    assert response.status_code == 200
    assert "Email is required" not in response.text
    assert "<small>That" not in response.text
    assert 'aria-invalid="false"' in response.text
    assert 'value="test@test.com"' in response.text


def test_email_other_well_formed_address(client: TestClient) -> None:
    """A different well-formed address is reported as taken."""
    response = client.post(
        EMAIL_URL, data={"email": "someone@example.com"}, headers=HTMX_HEADERS
    )
    assert response.status_code == 200
    assert TAKEN in response.text
    assert 'aria-invalid="true"' in response.text
    assert 'value="someone@example.com"' in response.text


def test_email_response_is_partial_that_rewires_itself(client: TestClient) -> None:
    """The partial re-posts to the email endpoint and keeps the indicator."""
    response = client.post(EMAIL_URL, data={"email": "x"}, headers=HTMX_HEADERS)
    assert 'hx-target="this"' in response.text
    assert 'hx-swap="outerHTML"' in response.text
    assert f'hx-post="http://testserver{EMAIL_URL}"' in response.text
    assert 'id="ind"' in response.text


def test_email_without_htmx_header_returns_same_partial(client: TestClient) -> None:
    """The email endpoint does not branch on the htmx header."""
    plain = client.post(EMAIL_URL, data={"email": "x"})
    htmx = client.post(EMAIL_URL, data={"email": "x"}, headers=HTMX_HEADERS)
    assert plain.status_code == 200
    assert plain.text == htmx.text


def test_email_get_not_allowed(client: TestClient) -> None:
    """The email endpoint accepts POST only."""
    response = client.get(EMAIL_URL)
    assert response.status_code == 405
    assert "POST" in response.headers["allow"]


def test_contact_delete_not_allowed(client: TestClient) -> None:
    """The contact route accepts GET and POST only."""
    assert client.delete("/inline-validation/contact/").status_code == 405


def test_route_names(client: TestClient) -> None:
    """The routes are reversible by name."""
    assert app.url_path_for("inline-validation:index") == "/inline-validation/"
    assert (
        app.url_path_for("inline-validation:contact") == "/inline-validation/contact/"
    )
    assert app.url_path_for("inline-validation:email") == EMAIL_URL


@pytest.mark.xfail(
    strict=True,
    reason="email is read with form['email'], so a missing field raises KeyError "
    "(HTTP 500) instead of a 4xx or a 'required' error",
)
def test_email_field_missing() -> None:
    """A request without the email field is handled gracefully."""
    with TestClient(app, raise_server_exceptions=False) as client:
        response = client.post(EMAIL_URL, data={}, headers=HTMX_HEADERS)
    assert response.status_code < 500
