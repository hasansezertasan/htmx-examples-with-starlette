# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
# Copyright (C) 2024 <hasansezertasan@gmail.com>
"""Infinite Scroll Example Routes."""

import asyncio
import random
from typing import cast

from asgi_htmx import HtmxRequest
from starlette.responses import HTMLResponse, RedirectResponse
from starlette.routing import Route, Router

from htmx_examples_with_starlette.templates import templates

__all__ = ["contacts", "generate_contact", "index"]


def generate_contact() -> dict[str, str]:
    """Generates a random contact.

    Returns:
        A contact with a random email and id.
    """
    possible = "ABCDEFG0123456789"
    return {
        "name": "Agent Smith",
        "email": f"void{random.randint(1000, 9999)}@example.com",
        "id": "".join(random.choice(possible) for _ in range(len(possible))),
        "status": "inactive",
    }


async def index(request: HtmxRequest) -> RedirectResponse:
    """Redirects to the first page of contacts.

    Returns:
        A redirect to page 1.
    """
    return RedirectResponse(url=request.url_for("infinite-scroll:contacts", page=1))


async def contacts(request: HtmxRequest) -> HTMLResponse:
    """Returns a page of random contacts, as table rows for htmx requests."""
    page = cast("int", request.path_params.get("page", 1))
    next_page = page + 1
    items = [generate_contact() for _ in range(10)]
    if request.scope["htmx"]:
        await asyncio.sleep(random.randint(0, 3))
        return templates.TemplateResponse(
            request,
            "infinite-scroll/partials/content.html",
            {"request": request, "items": items, "next_page": next_page},
        )
    return templates.TemplateResponse(
        request,
        "infinite-scroll/index.html",
        {"request": request, "items": items, "next_page": next_page},
    )


router = Router(
    routes=[
        Route("/", endpoint=index, methods=["GET"], name="index"),
        Route(
            "/contacts/{page:int}", endpoint=contacts, methods=["GET"], name="contacts"
        ),
    ]
)
