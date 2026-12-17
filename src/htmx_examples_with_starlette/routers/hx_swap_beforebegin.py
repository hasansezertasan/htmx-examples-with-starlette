# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
# Copyright (C) 2024 <hasansezertasan@gmail.com>
"""`hx-swap="beforebegin"` Example Routes."""

import random

from starlette.requests import Request
from starlette.responses import HTMLResponse
from starlette.routing import Route, Router

from htmx_examples_with_starlette.templates import templates

__all__ = ["content", "index"]


async def index(request: Request) -> HTMLResponse:
    """Returns the index page."""
    return templates.TemplateResponse(
        request, "hx-swap-beforebegin/index.html", {"request": request}
    )


async def content(request: Request) -> HTMLResponse:
    """Returns the content to swap in, with a random number."""
    random_number = random.randint(1, 100)
    return templates.TemplateResponse(
        request,
        "hx-swap-beforebegin/partials/content.html",
        {"request": request, "random_number": random_number},
    )


router = Router(
    routes=[
        Route("/", endpoint=index, methods=["GET"], name="index"),
        Route("/content", endpoint=content, methods=["GET"], name="content"),
    ]
)
