# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
# Copyright (C) 2024 <hasansezertasan@gmail.com>
"""HTMX Logging Middleware."""

from logging import Logger
from typing import TYPE_CHECKING, cast, override

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response
from starlette.types import ASGIApp

if TYPE_CHECKING:
    from asgi_htmx import HtmxDetails

__all__ = ["HTMXLoggingMiddleware"]


class HTMXLoggingMiddleware(BaseHTTPMiddleware):
    """HTMX Logging Middleware."""

    def __init__(self, app: ASGIApp, logger: Logger) -> None:
        """HTMX Logging Middleware.

        Args:
            app (ASGIApp): ASGI Application
            logger (Logger): Logger
        """
        super().__init__(app)
        self.logger: Logger = logger

    @override
    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        """Log the htmx details of the request, then pass it on.

        Returns:
            The response from the rest of the app.
        """
        # An assert, not an exception, on purpose: a missing HtmxMiddleware is
        # a wiring mistake, and the tests expect AssertionError.
        assert "htmx" in request.scope, (  # noqa: S101
            "HtmxMiddleware must be installed to access htmx details."
        )
        htmx = cast("HtmxDetails", request.scope["htmx"])
        if not htmx:
            return await call_next(request)
        data = {
            "method": request.method,
            "url": request.url.path,
            "HX-Boosted": htmx.boosted,
            "HX-Current-URL": htmx.current_url,
            "HX-History-Restore-Request": htmx.history_restore_request,
            "HX-Prompt": htmx.prompt,
            "HX-Target": htmx.target,
            "HX-Trigger-Name": htmx.trigger_name,
            "HX-Trigger": htmx.trigger,
        }
        for key, value in data.items():
            self.logger.info("%s:%s", key, value)
        response: Response = await call_next(request)
        data = {
            "HX-Location": response.headers.get("HX-Location", None),
            "HX-Push-Url": response.headers.get("HX-Push-Url", None),
            "HX-Redirect": response.headers.get("HX-Redirect", None),
            "HX-Refresh": response.headers.get("HX-Refresh", None),
            "HX-Replace-Url": response.headers.get("HX-Replace-Url", None),
            "HX-Reswap": response.headers.get("HX-Reswap", None),
            "HX-Retarget": response.headers.get("HX-Retarget", None),
            "HX-Reselect": response.headers.get("HX-Reselect", None),
            "HX-Trigger": response.headers.get("HX-Trigger", None),
            "HX-Trigger-After-Settle": response.headers.get(
                "HX-Trigger-After-Settle", None
            ),
            "HX-Trigger-After-Swap": response.headers.get(
                "HX-Trigger-After-Swap", None
            ),
        }
        for key, value in data.items():
            self.logger.info("%s:%s", key, value)
        return response
