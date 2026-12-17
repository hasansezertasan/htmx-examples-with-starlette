# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
# Copyright (C) 2024 <hasansezertasan@gmail.com>
"""Confirm With SweetAlert2 Example Routes."""

from asgi_htmx import HtmxDetails, HtmxRequest
from starlette.requests import Request
from starlette.responses import HTMLResponse, PlainTextResponse
from starlette.routing import Route, Router

from app.templates import templates


async def index(request: Request) -> HTMLResponse:
    """Returns the index page."""
    return templates.TemplateResponse(
        request, "confirm-javascript/index.html", {"request": request}
    )


async def confirmed(request: HtmxRequest) -> HTMLResponse:
    """Returns the message shown after the user confirms."""
    return PlainTextResponse("I'm clicked!")


router = Router(
    routes=[
        Route("/", endpoint=index, methods=["GET"], name="index"),
        Route("/confirmed", endpoint=confirmed, methods=["GET"], name="confirmed"),
    ]
)
