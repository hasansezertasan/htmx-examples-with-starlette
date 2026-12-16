# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
# Copyright (C) 2024 <hasansezertasan@gmail.com>
"""Bulk Update Example Routes."""

from asgi_htmx import HtmxRequest
from starlette.responses import HTMLResponse, RedirectResponse
from starlette.routing import Route, Router

from app.templates import templates

data = {
    "joe@smith.org": {"name": "Joe Smith", "status": "active"},
    "angie@macdowell.org": {"name": "Angie MacDowell", "status": "active"},
    "fuqua@tarkenton.org": {"name": "Fuqua Tarkenton", "status": "active"},
    "kim@yee.org": {"name": "Kim Yee", "status": "inactive"},
}


async def index(request: HtmxRequest) -> HTMLResponse:
    """Redirects to the contact page."""
    return RedirectResponse(url=request.url_for("bulk-update:users"))


async def users(request: HtmxRequest) -> HTMLResponse:
    """Returns a template response with the user data."""
    if request.scope["htmx"] and request.method == "POST":
        form = await request.form()
        activated = [key for key in form.keys() if key.startswith("active:")]
        for key, value in data.items():
            if f"active:{key}" in activated:
                data[key]["status"] = "active"
            else:
                data[key]["status"] = "inactive"
        return templates.TemplateResponse(
            request,
            "bulk-update/partials/message.html",
            {
                "request": request,
                "message": f"Activated {len(activated)} and deactivated {len(data) - len(activated)} users",
            },
        )
    return templates.TemplateResponse(
        request, "bulk-update/index.html", {"request": request, "data": data}
    )


router = Router(
    routes=[
        Route("/", endpoint=index, methods=["GET"], name="index"),
        Route("/users", endpoint=users, methods=["GET", "POST"], name="users"),
    ]
)
