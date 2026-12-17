# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
"""Shared fixtures for the HTMX example tests."""

import asyncio
import copy
import importlib
import pkgutil
import types
from collections.abc import Iterator
from typing import Any, cast

import pytest
from starlette.testclient import TestClient

import htmx_examples_with_starlette.routers
from htmx_examples_with_starlette.main import app as asgi_app

#: Header htmx sends with every request it makes.
HTMX_HEADERS = {"HX-Request": "true"}

ROUTER_MODULES = [
    importlib.import_module(f"htmx_examples_with_starlette.routers.{info.name}")
    for info in pkgutil.iter_modules(htmx_examples_with_starlette.routers.__path__)
]


@pytest.fixture
def client() -> Iterator[TestClient]:
    """Return a test client for the whole application.

    Yields:
        A client that runs the app's lifespan.
    """
    with TestClient(asgi_app) as test_client:
        yield test_client


def _snapshot(value: object) -> tuple[object, Any]:
    """Record a value and, for dicts and lists, the objects inside it."""
    if isinstance(value, dict):
        return value, {key: _snapshot(item) for key, item in value.items()}
    if isinstance(value, list):
        return value, [_snapshot(item) for item in value]
    return None, copy.deepcopy(value)


def _restore(snapshot: tuple[object, Any]) -> object:
    """Put a snapshot back in place, keeping every dict and list object.

    Tests parametrized with router data hold the original objects, so a
    restore that swapped in copies would leave them seeing later changes.
    """
    container, children = snapshot
    if isinstance(container, dict):
        restored = {key: _restore(child) for key, child in children.items()}
        container.clear()
        container.update(restored)
        return container
    if isinstance(container, list):
        cast("list[object]", container)[:] = [_restore(child) for child in children]
        return container
    return children


@pytest.fixture(autouse=True)
def _restore_router_state() -> Iterator[None]:
    """Restore the in-memory example data that some routes change."""
    saved = [
        _snapshot(value)
        for module in ROUTER_MODULES
        for name, value in vars(module).items()
        if not name.startswith("_") and isinstance(value, (dict, list))
    ]
    yield
    for snapshot in saved:
        _restore(snapshot)


@pytest.fixture(autouse=True)
def _no_sleep(monkeypatch: pytest.MonkeyPatch) -> None:
    """Skip the artificial delays that simulate slow responses."""

    async def sleep(_seconds: float) -> None:
        return None

    for module in ROUTER_MODULES:
        if any(value is asyncio.sleep for value in vars(module).values()):
            pytest.fail(f"{module.__name__} imports sleep directly; call asyncio.sleep")
        if hasattr(module, "asyncio"):
            monkeypatch.setattr(module, "asyncio", types.SimpleNamespace(sleep=sleep))
