# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
# Copyright (C) 2024 <hasansezertasan@gmail.com>
"""Root Routes."""

from starlette.requests import Request
from starlette.responses import HTMLResponse
from starlette.routing import Route, Router

from htmx_examples_with_starlette.templates import templates

__all__ = ["index"]


async def index(request: Request) -> HTMLResponse:
    """Returns the index page."""
    return templates.TemplateResponse(request, "root/index.html", {"request": request})


router = Router(routes=[Route("/", endpoint=index, methods=["GET"], name="index")])
