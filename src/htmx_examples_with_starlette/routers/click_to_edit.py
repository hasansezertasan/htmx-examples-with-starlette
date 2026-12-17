# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
# Copyright (C) 2024 <hasansezertasan@gmail.com>
"""Click To Edit Example Routes."""

from typing import cast

from asgi_htmx import HtmxRequest
from starlette.exceptions import HTTPException
from starlette.requests import Request
from starlette.responses import HTMLResponse, RedirectResponse
from starlette.routing import Route, Router

from htmx_examples_with_starlette.templates import templates

__all__ = ["contact", "edit", "get_contact", "index"]


data = [{"first_name": "Joe", "last_name": "Blow", "email": "joe@blow.com"}]


async def index(request: HtmxRequest) -> RedirectResponse:
    """Redirects to the first contact.

    Returns:
        A redirect to contact 0.
    """
    return RedirectResponse(url=request.url_for("click-to-edit:contact", id=0))


#: Fields the edit form sends; anything else in a PUT is ignored.
EDITABLE_FIELDS = ("first_name", "last_name", "email")


def get_contact(request: Request) -> dict[str, str]:
    """Returns the contact named by the id path parameter.

    Returns:
        The contact.

    Raises:
        HTTPException: 404 when no contact has that id.
    """
    contact_id = cast("int", request.path_params["id"])
    if contact_id >= len(data):
        raise HTTPException(status_code=404)
    return data[contact_id]


async def contact(request: HtmxRequest) -> HTMLResponse:
    """Returns the contact, after saving the edit form on PUT."""
    person = get_contact(request)
    if request.method == "PUT":
        form = await request.form()
        person.update({key: str(form[key]) for key in EDITABLE_FIELDS if key in form})
    if request.scope["htmx"]:
        return templates.TemplateResponse(
            request,
            "click-to-edit/partials/content.html",
            {"request": request, "data": person},
        )
    return templates.TemplateResponse(
        request, "click-to-edit/index.html", {"request": request, "data": person}
    )


async def edit(request: Request) -> HTMLResponse:
    """Returns a form to edit the contact."""
    return templates.TemplateResponse(
        request,
        "click-to-edit/partials/form.html",
        {"request": request, "data": get_contact(request)},
    )


router = Router(
    routes=[
        Route("/", endpoint=index, methods=["GET"], name="index"),
        Route(
            "/contact/{id:int}",
            endpoint=contact,
            methods=["GET", "PUT"],
            name="contact",
        ),
        Route("/contact/{id:int}/edit", endpoint=edit, methods=["GET"], name="edit"),
    ]
)
