# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
# Copyright (C) 2024 <hasansezertasan@gmail.com>
"""Popover (Pico CSS) Example Routes."""

from starlette.requests import Request
from starlette.responses import HTMLResponse
from starlette.routing import Route, Router

from htmx_examples_with_starlette.templates import templates

__all__ = ["index", "popover"]


async def index(request: Request) -> HTMLResponse:
    """Returns the index page."""
    return templates.TemplateResponse(
        request, "popover-picocss/index.html", {"request": request}
    )


async def popover(request: Request) -> HTMLResponse:
    """Returns the popover page."""
    return templates.TemplateResponse(
        request, "popover-picocss/partials/content.html", {"request": request}
    )


router = Router(
    routes=[
        Route("/", endpoint=index, methods=["GET"], name="index"),
        Route("/popover", endpoint=popover, methods=["GET"], name="popover"),
    ]
)
