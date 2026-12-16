# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
# Copyright (C) 2024 <hasansezertasan@gmail.com>
"""HTMX Logging Middleware."""

from logging import Logger

from asgi_htmx import HtmxDetails
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response
from starlette.types import ASGIApp


class HTMXLoggingMiddleware(BaseHTTPMiddleware):
    """HTMX Logging Middleware."""

    def __init__(
        self,
        app: ASGIApp,
        logger: Logger,
    ) -> None:
        """HTMX Logging Middleware.

        Args:
            app (ASGIApp): ASGI Application
            logger (Logger): Logger
        """
        super().__init__(app)
        self.logger = logger

    async def dispatch(
        self,
        request: Request,
        call_next: RequestResponseEndpoint,
    ) -> Response:
        """Dispatch method for HTMX Logging Middleware."""
        assert (
            "htmx" in request.scope
        ), "HtmxMiddleware must be installed to access htmx details."
        htmx: HtmxDetails = request.scope["htmx"]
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
            self.logger.info(f"{key}:{value}")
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
            self.logger.info(f"{key}:{value}")
        return response
