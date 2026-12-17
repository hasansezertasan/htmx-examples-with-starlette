# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
# Copyright (C) 2024 <hasansezertasan@gmail.com>
"""Edit Row Example Routes."""

from typing import Any, cast

from asgi_htmx import HtmxRequest
from starlette.exceptions import HTTPException
from starlette.requests import Request
from starlette.responses import HTMLResponse, RedirectResponse
from starlette.routing import Route, Router

from htmx_examples_with_starlette.templates import templates

__all__ = ["contact", "contacts", "edit", "get_item", "index"]


# Rows hold mixed values that the edit form overwrites.
items: list[dict[str, Any]] = [  # pyright: ignore[reportExplicitAny]
    {"id": 0, "name": "Joe Smith", "email": "joe@smith.org", "status": "Active"},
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
    {"id": 3, "name": "Kim Yee", "email": "kim@yee.org", "status": "Inactive"},
]


async def index(request: HtmxRequest) -> RedirectResponse:
    """Redirects to the contacts table.

    Returns:
        A redirect to the contacts table.
    """
    return RedirectResponse(url=request.url_for("edit-row:contacts"))


async def contacts(request: HtmxRequest) -> HTMLResponse:
    """Returns the page with the contacts table."""
    return templates.TemplateResponse(
        request, "edit-row/index.html", {"request": request, "items": items}
    )


#: Fields the edit form sends; anything else in a PUT is ignored.
EDITABLE_FIELDS = ("name", "email")


def get_item(item_id: int) -> dict[str, Any]:  # pyright: ignore[reportExplicitAny]
    """Returns the contact with the given id.

    Returns:
        The contact.

    Raises:
        HTTPException: 404 when no contact has that id.
    """
    for item in items:
        if item["id"] == item_id:
            return item
    raise HTTPException(status_code=404)


async def contact(request: HtmxRequest) -> HTMLResponse:
    """Returns the contact row, after saving the edit form on PUT."""
    item = get_item(cast("int", request.path_params["id"]))
    if request.method == "PUT":
        form = await request.form()
        item.update({key: form[key] for key in EDITABLE_FIELDS if key in form})
    return templates.TemplateResponse(
        request, "edit-row/partials/content.html", {"request": request, "item": item}
    )


async def edit(request: Request) -> HTMLResponse:
    """Returns a form to edit the contact."""
    return templates.TemplateResponse(
        request,
        "edit-row/partials/form.html",
        {"request": request, "item": get_item(cast("int", request.path_params["id"]))},
    )


router = Router(
    routes=[
        Route("/", endpoint=index, methods=["GET"], name="index"),
        Route("/contacts", endpoint=contacts, methods=["GET"], name="contacts"),
        Route(
            "/contact/{id:int}",
            endpoint=contact,
            methods=["GET", "PUT"],
            name="contact",
        ),
        Route("/contact/{id:int}/edit", endpoint=edit, methods=["GET"], name="edit"),
    ]
)
