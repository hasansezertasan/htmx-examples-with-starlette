# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
# Copyright (C) 2024 <hasansezertasan@gmail.com>
"""Delete Row Example Routes."""

from asgi_htmx import HtmxRequest
from starlette.requests import Request
from starlette.responses import HTMLResponse, RedirectResponse
from starlette.routing import Route, Router

from app.templates import templates

items = [
    {
        "id": 0,
        "name": "Joe Smith",
        "email": "joe@smith.org",
        "status": "Active",
    },
    {
        "id": 1,
        "name": "Angie MacDowell",
        "email": "angie@macdowell.org",
        "status": "Active",
    },
    {
        "id": 2,
        "name": "Fuqua Tarkenton",
        "email": "fuqua@tarkenton.org",
        "status": "Active",
    },
    {
        "id": 3,
        "name": "Kim Yee",
        "email": "kim@yee.org",
        "status": "Inactive",
    },
]


async def index(request: HtmxRequest) -> HTMLResponse:
    """Redirects to the contact page."""
    return RedirectResponse(url=request.url_for("edit-row:contacts"))


async def contacts(request: HtmxRequest) -> HTMLResponse:
    """Returns a template response with the contact data."""
    return templates.TemplateResponse(
        request,
        "edit-row/index.html",
        {"request": request, "items": items},
    )


async def contact(request: HtmxRequest) -> HTMLResponse:
    """Returns a template response with the contact data."""
    id: int = request.path_params.get("id", 0)
    form = {}
    if request.method == "PUT":
        form = await request.form()
    for idx, item in enumerate(items):
        if item["id"] == id:
            items[idx].update(form)
            data = items[idx]
            break
    return templates.TemplateResponse(
        request,
        "edit-row/partials/content.html",
        {"request": request, "item": data},
    )


async def edit(request: Request) -> HTMLResponse:
    """Returns a template response with a form to edit the contact data."""
    id: int = request.path_params.get("id", 0)
    for item in items:
        if item["id"] == id:
            data = item
            break
    return templates.TemplateResponse(
        request,
        "edit-row/partials/form.html",
        {"request": request, "item": data},
    )


router = Router(
    routes=[
        Route("/", endpoint=index, methods=["GET"], name="index"),
        Route(
            "/contacts",
            endpoint=contacts,
            methods=["GET"],
            name="contacts",
        ),
        Route(
            "/contact/{id:int}",
            endpoint=contact,
            methods=["GET", "PUT"],
            name="contact",
        ),
        Route("/contact/{id:int}/edit", endpoint=edit, methods=["GET"], name="edit"),
    ]
)
