# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
# Copyright (C) 2024 <hasansezertasan@gmail.com>
"""Delete Row Example Routes."""

from asgi_htmx import HtmxRequest
from starlette.exceptions import HTTPException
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


#: Fields the edit form sends; anything else in a PUT is ignored.
EDITABLE_FIELDS = ("name", "email")


def get_item(id: int) -> dict:
    """Returns the contact with the given id, or raises a 404."""
    for item in items:
        if item["id"] == id:
            return item
    raise HTTPException(status_code=404)


async def contact(request: HtmxRequest) -> HTMLResponse:
    """Returns the contact row, after saving the edit form on PUT."""
    item = get_item(request.path_params["id"])
    if request.method == "PUT":
        form = await request.form()
        item.update({key: form[key] for key in EDITABLE_FIELDS if key in form})
    return templates.TemplateResponse(
        request,
        "edit-row/partials/content.html",
        {"request": request, "item": item},
    )


async def edit(request: Request) -> HTMLResponse:
    """Returns a template response with a form to edit the contact data."""
    return templates.TemplateResponse(
        request,
        "edit-row/partials/form.html",
        {"request": request, "item": get_item(request.path_params["id"])},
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
