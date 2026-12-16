# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
"""Tests for the dialogs example."""

from starlette.testclient import TestClient

from tests.conftest import HTMX_HEADERS

SUBMIT = "/dialogs/submit"


def test_index_renders_prompt_button(client: TestClient) -> None:
    """The index page has a button that posts with a prompt and confirm."""
    response = client.get("/dialogs/")
    assert response.status_code == 200
    assert "<title>Dialogs - Browser</title>" in response.text
    assert f'hx-post="http://testserver{SUBMIT}"' in response.text
    assert 'hx-prompt="Enter a string"' in response.text
    assert 'hx-confirm="Are you sure?"' in response.text
    assert 'hx-target="#response"' in response.text
    assert 'id="response"' in response.text


def test_index_with_htmx_header_renders_same_page(client: TestClient) -> None:
    """The index route does not special-case htmx requests."""
    response = client.get("/dialogs/", headers=HTMX_HEADERS)
    assert response.status_code == 200
    assert "hx-prompt" in response.text


def test_submit_echoes_prompt(client: TestClient) -> None:
    """The submit route echoes the HX-Prompt header value."""
    response = client.post(SUBMIT, headers={**HTMX_HEADERS, "HX-Prompt": "hello"})
    assert response.status_code == 200
    assert response.text == "User entered <i>hello</i>"
    assert response.headers["content-type"].startswith("text/plain")


def test_submit_echoes_prompt_with_spaces(client: TestClient) -> None:
    """A prompt with spaces is echoed unchanged."""
    response = client.post(SUBMIT, headers={**HTMX_HEADERS, "HX-Prompt": "two words"})
    assert response.text == "User entered <i>two words</i>"


def test_submit_without_prompt_header(client: TestClient) -> None:
    """Without a prompt the route reports that no value was entered."""
    response = client.post(SUBMIT, headers=HTMX_HEADERS)
    assert response.status_code == 200
    assert response.text == "User entered <i>None</i>"


def test_submit_with_empty_prompt(client: TestClient) -> None:
    """An empty prompt is treated like a missing one."""
    response = client.post(SUBMIT, headers={**HTMX_HEADERS, "HX-Prompt": ""})
    assert response.status_code == 200
    assert response.text.startswith("User entered <i>")


def test_submit_without_hx_request_header_still_reads_prompt(
    client: TestClient,
) -> None:
    """The prompt header is read even when HX-Request is absent."""
    response = client.post(SUBMIT, headers={"HX-Prompt": "hello"})
    assert response.status_code == 200
    assert response.text == "User entered <i>hello</i>"


def test_submit_does_not_escape_prompt(client: TestClient) -> None:
    """The prompt is returned as-is, markup included (plain text response)."""
    response = client.post(SUBMIT, headers={**HTMX_HEADERS, "HX-Prompt": "<b>x</b>"})
    assert "<b>x</b>" in response.text
    assert "&lt;" not in response.text


def test_submit_rejects_get(client: TestClient) -> None:
    """The submit route only accepts POST."""
    assert client.get(SUBMIT).status_code == 405


def test_index_rejects_post(client: TestClient) -> None:
    """The index route only accepts GET."""
    assert client.post("/dialogs/").status_code == 405
