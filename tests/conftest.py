# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
"""Shared fixtures for the HTMX example tests."""

import asyncio
import copy
import importlib
import pkgutil
import types
from collections.abc import Iterator

import pytest
from starlette.testclient import TestClient

import app.routers
from app.main import app as asgi_app

#: Header htmx sends with every request it makes.
HTMX_HEADERS = {"HX-Request": "true"}

ROUTER_MODULES = [
    importlib.import_module(f"app.routers.{info.name}")
    for info in pkgutil.iter_modules(app.routers.__path__)
]


@pytest.fixture
def client() -> Iterator[TestClient]:
    """Return a test client for the whole application."""
    with TestClient(asgi_app) as test_client:
        yield test_client


@pytest.fixture(autouse=True)
def _restore_router_state() -> Iterator[None]:
    """Restore the in-memory example data that some routes change."""
    saved = {
        (module, name): copy.deepcopy(value)
        for module in ROUTER_MODULES
        for name, value in vars(module).items()
        if not name.startswith("_") and isinstance(value, (dict, list))
    }
    yield
    for (module, name), value in saved.items():
        current = getattr(module, name)
        current.clear()
        current.update(value) if isinstance(current, dict) else current.extend(value)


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
