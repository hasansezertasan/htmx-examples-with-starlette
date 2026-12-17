# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
"""Tests for the root router and the example catalog it renders."""

import pytest
from starlette.testclient import TestClient

from htmx_examples_with_starlette.main import app
from tests.conftest import HTMX_HEADERS

CATALOG_LINKS = [
    "click-to-edit:index",
    "bulk-update:index",
    "click-to-load:index",
    "delete-row:index",
    "edit-row:index",
    "lazy-load:index",
    "inline-validation:index",
    "infinite-scroll:index",
    "dialogs:index",
    "confirm-click-custom:index",
    "confirm-javascript:index",
    "modal-picocss:index",
    "popover-picocss:index",
    "hx-swap-inner-html:index",
    "hx-swap-outer-html:index",
    "hx-swap-beforebegin:index",
    "hx-swap-afterend:index",
    "hx-swap-afterbegin:index",
    "hx-swap-beforeend:index",
]


def test_index_renders_homepage(client: TestClient) -> None:
    """The root URL renders the homepage template."""
    response = client.get("/")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert "<title>Homepage</title>" in response.text
    assert "<h2>Homepage</h2>" in response.text


def test_index_route_name(client: TestClient) -> None:
    """The root route is reversible as ``index``."""
    assert app.url_path_for("index") == "/"


def test_index_lists_every_example(client: TestClient) -> None:
    """The catalog links to every mounted example index page."""
    text = client.get("/").text
    for name in CATALOG_LINKS:
        assert f'href="http://testserver{app.url_path_for(name)}"' in text, name


def test_index_links_to_official_htmx_docs(client: TestClient) -> None:
    """The catalog links to the official htmx examples."""
    text = client.get("/").text
    assert "https://htmx.org/examples/lazy-load/" in text
    assert "https://htmx.org/examples/infinite-scroll/" in text
    assert "Official Examples" in text
    assert "Extra Examples" in text


def test_index_loads_static_assets(client: TestClient) -> None:
    """The page references htmx and PicoCSS, and the assets are served."""
    text = client.get("/").text
    assert "/static/vendor/htmx/htmx.js" in text
    assert "/static/vendor/picocss/pico.classless.min.css" in text
    assert client.get("/static/vendor/htmx/htmx.js").status_code == 200
    assert (
        client.get("/static/vendor/picocss/pico.classless.min.css").status_code == 200
    )
    assert (
        client.get("/static/vendor/sweetalert2/sweetalert2.all.min.js").status_code
        == 200
    )


def test_index_with_htmx_header_returns_full_page(client: TestClient) -> None:
    """The root route has no partial, so htmx requests get the full page."""
    response = client.get("/", headers=HTMX_HEADERS)
    assert response.status_code == 200
    assert "<html" in response.text


def test_index_rejects_post(client: TestClient) -> None:
    """The root route accepts GET only."""
    response = client.post("/")
    assert response.status_code == 405
    assert "GET" in response.headers["allow"]


def test_unknown_path_is_not_found(client: TestClient) -> None:
    """An unknown URL returns 404."""
    assert client.get("/no-such-example").status_code == 404


@pytest.mark.parametrize(
    "page", ["/confirm-javascript/", "/confirm-click-custom/", "/edit-row/"]
)
def test_sweetalert_pages_load_the_vendored_copy(client: TestClient, page: str) -> None:
    """The SweetAlert2 examples load the vendored script, not a CDN."""
    response = client.get(page)
    src = "http://testserver/static/vendor/sweetalert2/sweetalert2.all.min.js"
    assert f'<script src="{src}"></script>' in response.text
    assert "cdn.jsdelivr.net" not in response.text
    assert client.get(src).status_code == 200
