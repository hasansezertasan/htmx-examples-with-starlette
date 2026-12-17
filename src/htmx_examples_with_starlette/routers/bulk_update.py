# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
# Copyright (C) 2024 <hasansezertasan@gmail.com>
"""Bulk Update Example Routes."""

from asgi_htmx import HtmxRequest
from starlette.responses import HTMLResponse, RedirectResponse
from starlette.routing import Route, Router

from htmx_examples_with_starlette.templates import templates

__all__ = ["index", "users"]


data = {
    "joe@smith.org": {"name": "Joe Smith", "status": "active"},
    "angie@macdowell.org": {"name": "Angie MacDowell", "status": "active"},
    "fuqua@tarkenton.org": {"name": "Fuqua Tarkenton", "status": "active"},
    "kim@yee.org": {"name": "Kim Yee", "status": "inactive"},
}


async def index(request: HtmxRequest) -> RedirectResponse:
    """Redirects to the users table.

    Returns:
        A redirect to the users table.
    """
    return RedirectResponse(url=request.url_for("bulk-update:users"))


async def users(request: HtmxRequest) -> HTMLResponse:
    """Returns the users table.

    An htmx POST saves the statuses and returns a summary instead.

    Returns:
        The users table, or the summary message.
    """
    if request.scope["htmx"] and request.method == "POST":
        form = await request.form()
        activated = [key for key in data if f"active:{key}" in form]
        for key, value in data.items():
            value["status"] = "active" if key in activated else "inactive"
        return templates.TemplateResponse(
            request,
            "bulk-update/partials/message.html",
            {
                "request": request,
                "message": (
                    f"Activated {len(activated)} and deactivated "
                    f"{len(data) - len(activated)} users"
                ),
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
