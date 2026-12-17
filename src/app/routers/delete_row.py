# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
# Copyright (C) 2024 <hasansezertasan@gmail.com>
"""Delete Row Example Routes."""

from asgi_htmx import HtmxRequest
from starlette.exceptions import HTTPException
from starlette.responses import HTMLResponse, RedirectResponse, Response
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
    """Redirects to the contacts table."""
    return RedirectResponse(url=request.url_for("delete-row:contact", id=0))


async def contacts(request: HtmxRequest) -> HTMLResponse:
    """Returns the contacts table; an htmx DELETE removes the contact instead."""
    if request.scope["htmx"] and request.method == "DELETE":
        id: int = request.path_params.get("id")
        item = next((item for item in items if item["id"] == id), None)
        if item is None:
            raise HTTPException(status_code=404)
        items.remove(item)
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
