# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
"""Tests for the HTMX logging middleware."""

import logging

import pytest
from asgi_htmx import HtmxMiddleware
from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.requests import Request
from starlette.responses import PlainTextResponse, Response
from starlette.routing import Route
from starlette.testclient import TestClient

from htmx_examples_with_starlette.logger import logger
from htmx_examples_with_starlette.middlewares.htmx_logging import HTMXLoggingMiddleware
from tests.conftest import HTMX_HEADERS

ALL_HEADERS = {
    **HTMX_HEADERS,
    "HX-Boosted": "true",
    "HX-Current-URL": "http://testserver/page",
    "HX-History-Restore-Request": "true",
    "HX-Prompt": "yes",
    "HX-Target": "target-id",
    "HX-Trigger-Name": "trigger-name",
    "HX-Trigger": "trigger-id",
}


async def endpoint(request: Request) -> Response:
    """Return a plain response carrying htmx response headers."""
    return PlainTextResponse(
        "ok",
        headers={
            "HX-Redirect": "/elsewhere",
            "HX-Push-Url": "/pushed",
            "HX-Trigger": "done",
        },
    )


def build_client(*, with_htmx: bool = True) -> TestClient:
    """Build a tiny app that uses the middleware under test."""
    middleware = [Middleware(HTMXLoggingMiddleware, logger=logger)]
    if with_htmx:
        middleware.insert(0, Middleware(HtmxMiddleware))
    return TestClient(Starlette(routes=[Route("/", endpoint)], middleware=middleware))


def messages(caplog: pytest.LogCaptureFixture) -> list[str]:
    """Return the messages logged by the HTMX logger."""
    return [r.getMessage() for r in caplog.records if r.name == "HTMX"]


def test_plain_request_logs_nothing(caplog: pytest.LogCaptureFixture) -> None:
    """A request without the HX-Request header is not logged."""
    with caplog.at_level(logging.INFO, logger="HTMX"):
        response = build_client().get("/")
    assert response.status_code == 200
    assert messages(caplog) == []


def test_plain_request_passes_response_through() -> None:
    """The response of a plain request is returned untouched."""
    response = build_client().get("/")
    assert response.text == "ok"
    assert response.headers["HX-Redirect"] == "/elsewhere"


def test_htmx_request_logs_request_details(caplog: pytest.LogCaptureFixture) -> None:
    """An htmx request logs every request header it carries."""
    with caplog.at_level(logging.INFO, logger="HTMX"):
        build_client().get("/", headers=ALL_HEADERS)
    logged = messages(caplog)
    assert "method:GET" in logged
    assert "url:/" in logged
    assert "HX-Boosted:True" in logged
    assert "HX-Current-URL:http://testserver/page" in logged
    assert "HX-History-Restore-Request:True" in logged
    assert "HX-Prompt:yes" in logged
    assert "HX-Target:target-id" in logged
    assert "HX-Trigger-Name:trigger-name" in logged
    assert "HX-Trigger:trigger-id" in logged


def test_htmx_request_logs_missing_headers_as_none(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Absent htmx headers are logged as falsy values."""
    with caplog.at_level(logging.INFO, logger="HTMX"):
        build_client().get("/", headers=HTMX_HEADERS)
    logged = messages(caplog)
    assert "HX-Boosted:False" in logged
    assert "HX-Prompt:None" in logged
    assert "HX-Target:None" in logged


def test_htmx_request_logs_response_headers(caplog: pytest.LogCaptureFixture) -> None:
    """The htmx headers of the response are logged after the request ones."""
    with caplog.at_level(logging.INFO, logger="HTMX"):
        build_client().get("/", headers=HTMX_HEADERS)
    logged = messages(caplog)
    assert "HX-Redirect:/elsewhere" in logged
    assert "HX-Push-Url:/pushed" in logged
    assert "HX-Trigger:done" in logged
    assert "HX-Refresh:None" in logged
    assert "HX-Reswap:None" in logged
    assert logged.index("method:GET") < logged.index("HX-Redirect:/elsewhere")


def test_htmx_request_logs_http_method(caplog: pytest.LogCaptureFixture) -> None:
    """The HTTP method of the request is logged."""
    app = Starlette(
        routes=[Route("/", endpoint, methods=["POST"])],
        middleware=[
            Middleware(HtmxMiddleware),
            Middleware(HTMXLoggingMiddleware, logger=logger),
        ],
    )
    with caplog.at_level(logging.INFO, logger="HTMX"):
        TestClient(app).post("/", headers=HTMX_HEADERS)
    assert "method:POST" in messages(caplog)


def test_logs_through_the_injected_logger(caplog: pytest.LogCaptureFixture) -> None:
    """The middleware writes to the logger it is given, not a global one."""
    other = logging.getLogger("other-htmx-logger")
    app = Starlette(
        routes=[Route("/", endpoint)],
        middleware=[
            Middleware(HtmxMiddleware),
            Middleware(HTMXLoggingMiddleware, logger=other),
        ],
    )
    with caplog.at_level(logging.INFO):
        TestClient(app).get("/", headers=HTMX_HEADERS)
    assert any(r.name == "other-htmx-logger" for r in caplog.records)
    assert messages(caplog) == []


def test_requires_htmx_middleware() -> None:
    """Without HtmxMiddleware the middleware fails its assertion."""
    with pytest.raises(AssertionError, match="HtmxMiddleware must be installed"):
        build_client(with_htmx=False).get("/")


def test_assertion_applies_to_htmx_requests_too() -> None:
    """The assertion fires for htmx requests as well."""
    with pytest.raises(AssertionError, match="HtmxMiddleware must be installed"):
        build_client(with_htmx=False).get("/", headers=HTMX_HEADERS)


def test_real_app_logs_htmx_requests(
    client: TestClient, caplog: pytest.LogCaptureFixture
) -> None:
    """The real application logs htmx requests and not plain ones."""
    with caplog.at_level(logging.INFO, logger="HTMX"):
        client.get("/popover-picocss/popover")
        assert messages(caplog) == []
        client.get("/popover-picocss/popover", headers=HTMX_HEADERS)
    assert "url:/popover-picocss/popover" in messages(caplog)
