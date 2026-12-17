# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
# Copyright (C) 2024 <hasansezertasan@gmail.com>
"""Modal (Pico CSS) Example Routes."""

from starlette.requests import Request
from starlette.responses import HTMLResponse
from starlette.routing import Route, Router

from htmx_examples_with_starlette.templates import templates

__all__ = ["index", "modal"]


async def index(request: Request) -> HTMLResponse:
    """Returns the index page."""
    return templates.TemplateResponse(
        request, "modal-picocss/index.html", {"request": request}
    )


async def modal(request: Request) -> HTMLResponse:
    """Returns the modal page."""
    return templates.TemplateResponse(
        request, "modal-picocss/partials/content.html", {"request": request}
    )


router = Router(
    routes=[
        Route("/", endpoint=index, methods=["GET"], name="index"),
        Route("/modal", endpoint=modal, methods=["GET"], name="modal"),
    ]
)
