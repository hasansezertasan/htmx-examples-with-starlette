# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
"""Every GET route renders, as a full page and as an htmx partial."""

import pytest
from starlette.routing import Mount, Route
from starlette.testclient import TestClient

from app.main import app
from tests.conftest import HTMX_HEADERS


def _get_paths(routes: list, prefix: str = "") -> list[str]:
    paths = []
    for route in routes:
        if isinstance(route, Mount):
            if route.name != "static":
                paths += _get_paths(route.routes, prefix + route.path)
        elif (
            isinstance(route, Route)
            and "GET" in route.methods
            and "{" not in route.path
        ):
            paths.append(prefix + route.path)
    return paths


@pytest.mark.parametrize("path", _get_paths(app.routes))
@pytest.mark.parametrize("headers", [{}, HTMX_HEADERS], ids=["page", "htmx"])
def test_get_route_does_not_fail(
    client: TestClient, path: str, headers: dict[str, str]
) -> None:
    """A GET without path parameters never answers with a server error."""
    response = client.get(path, headers=headers)
    assert response.status_code < 500
