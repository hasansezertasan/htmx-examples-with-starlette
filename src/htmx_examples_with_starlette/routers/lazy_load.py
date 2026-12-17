# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
# Copyright (C) 2024 <hasansezertasan@gmail.com>
"""Lazy Loading Example Routes."""

import asyncio
import random

from starlette.requests import Request
from starlette.responses import HTMLResponse
from starlette.routing import Route, Router

from htmx_examples_with_starlette.templates import templates

__all__ = ["graph", "index"]


async def index(request: Request) -> HTMLResponse:
    """Returns the index page."""
    return templates.TemplateResponse(
        request, "lazy-load/index.html", {"request": request}
    )


async def graph(request: Request) -> HTMLResponse:
    """Returns the lazily loaded graph after a simulated delay."""
    await asyncio.sleep(random.randint(1, 3))
    return templates.TemplateResponse(
        request, "lazy-load/partials/content.html", {"request": request}
    )


router = Router(
    routes=[
        Route("/", endpoint=index, methods=["GET"], name="index"),
        Route("/graph", endpoint=graph, methods=["GET"], name="graph"),
    ]
)
