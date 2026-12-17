# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
"""Every GET route renders, as a full page and as an htmx partial."""

import pytest
from starlette.routing import BaseRoute, Mount, Route
from starlette.testclient import TestClient

from htmx_examples_with_starlette.main import app
from tests.conftest import HTMX_HEADERS


def _get_paths(routes: list[BaseRoute], prefix: str = "") -> list[str]:
    paths = []
    for route in routes:
        if isinstance(route, Mount):
            if route.name != "static":
                paths += _get_paths(route.routes, prefix + route.path)
        elif (
            isinstance(route, Route)
            and route.methods is not None
            and "GET" in route.methods
            and "{" not in route.path
        ):
            paths.append(prefix + route.path)
    return paths


@pytest.mark.parametrize("path", _get_paths(app.routes))
@pytest.mark.parametrize("headers", [{}, HTMX_HEADERS], ids=["page", "htmx"])
def test_get_route_renders(
    client: TestClient, path: str, headers: dict[str, str]
) -> None:
    """A GET without path parameters renders, following any redirect."""
    response = client.get(path, headers=headers)
    assert response.status_code == 200
