# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
# Copyright (C) 2024 <hasansezertasan@gmail.com>
"""Delete Row Example Routes."""

from asgi_htmx import HtmxRequest
from starlette.responses import HTMLResponse, RedirectResponse, Response
from starlette.routing import Route, Router

from app.templates import templates

items = [
    {
        "name": "Joe Smith",
        "email": "joe@smith.org",
        "status": "Active",
    },
    {
        "name": "Angie MacDowell",
        "email": "angie@macdowell.org",
        "status": "Active",
    },
    {
        "name": "Fuqua Tarkenton",
        "email": "fuqua@tarkenton.org",
        "status": "Active",
    },
    {
        "name": "Kim Yee",
        "email": "kim@yee.org",
        "status": "Inactive",
    },
]


async def index(request: HtmxRequest) -> HTMLResponse:
    """Redirects to the contact page."""
    return RedirectResponse(url=request.url_for("delete-row:contact", id=0))


async def contacts(request: HtmxRequest) -> HTMLResponse:
    """Returns a template response with the user data."""
    if request.scope["htmx"] and request.method == "DELETE":
        id: int = request.path_params.get("id")
        del items[id]
        return Response(status_code=200)
    return templates.TemplateResponse(
        request,
        "delete-row/index.html",
        {"request": request, "items": items},
    )


router = Router(
    routes=[
        Route("/", endpoint=index, methods=["GET"], name="index"),
        Route(
            "/contact/{id:int}",
            endpoint=contacts,
            methods=["GET", "DELETE"],
            name="contact",
        ),
    ]
)
