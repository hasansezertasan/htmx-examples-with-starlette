# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
# Copyright (C) 2024 <hasansezertasan@gmail.com>
"""Dialogs Example Routes."""

import html

from asgi_htmx import HtmxDetails, HtmxRequest
from starlette.requests import Request
from starlette.responses import HTMLResponse, PlainTextResponse
from starlette.routing import Route, Router

from htmx_examples_with_starlette.templates import templates

__all__ = ["index", "submit"]


async def index(request: Request) -> HTMLResponse:
    """Returns the index page."""
    return templates.TemplateResponse(
        request, "dialogs/index.html", {"request": request}
    )


async def submit(request: HtmxRequest) -> PlainTextResponse:
    """Returns the text the user entered in the prompt, escaped."""
    htmx: HtmxDetails = request.scope["htmx"]
    # The prompt is escaped with html.escape before it goes into the markup.
    # nosemgrep
    return PlainTextResponse(f"User entered <i>{html.escape(htmx.prompt or '')}</i>")


router = Router(
    routes=[
        Route("/", endpoint=index, methods=["GET"], name="index"),
        Route("/submit", endpoint=submit, methods=["POST"], name="submit"),
    ]
)
