# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
# Copyright (C) 2024 <hasansezertasan@gmail.com>
"""Click To Edit Example Routes."""

from asgi_htmx import HtmxRequest
from starlette.exceptions import HTTPException
from starlette.requests import Request
from starlette.responses import HTMLResponse, RedirectResponse
from starlette.routing import Route, Router

from app.templates import templates

data = [{"first_name": "Joe", "last_name": "Blow", "email": "joe@blow.com"}]


async def index(request: HtmxRequest) -> HTMLResponse:
    """Redirects to the contact page."""
    return RedirectResponse(url=request.url_for("click-to-edit:contact", id=0))


async def contact(request: HtmxRequest) -> HTMLResponse:
    """Returns a template response with the contact data."""
    id: int = request.path_params.get("id", 0)
    if not 0 <= id < len(data):
        raise HTTPException(status_code=404)
    if request.method == "PUT":
        form = await request.form()
        data[id].update(form)
    if request.scope["htmx"]:
        return templates.TemplateResponse(
            request,
            "click-to-edit/partials/content.html",
            {"request": request, "data": data[id]},
        )
    return templates.TemplateResponse(
        request, "click-to-edit/index.html", {"request": request, "data": data[id]}
    )


async def edit(request: Request) -> HTMLResponse:
    """Returns a template response with a form to edit the contact data."""
    id: int = request.path_params.get("id", 0)
    if not 0 <= id < len(data):
        raise HTTPException(status_code=404)
    return templates.TemplateResponse(
        request,
        "click-to-edit/partials/form.html",
        {"request": request, "data": data[id]},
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
