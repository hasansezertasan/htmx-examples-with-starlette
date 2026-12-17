# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
# Copyright (C) 2024 <hasansezertasan@gmail.com>
"""Dialogs Example Routes."""

from asgi_htmx import HtmxDetails, HtmxRequest
from starlette.requests import Request
from starlette.responses import HTMLResponse, PlainTextResponse
from starlette.routing import Route, Router

from app.templates import templates


async def index(request: Request) -> HTMLResponse:
    """Returns the index page."""
    return templates.TemplateResponse(
        request, "dialogs/index.html", {"request": request}
    )


async def submit(request: HtmxRequest) -> HTMLResponse:
    """Returns the text the user entered in the prompt."""
    htmx: HtmxDetails = request.scope["htmx"]
    return PlainTextResponse(f"User entered <i>{htmx.prompt}</i>")


router = Router(
    routes=[
        Route("/", endpoint=index, methods=["GET"], name="index"),
        Route("/submit", endpoint=submit, methods=["POST"], name="submit"),
    ]
)
