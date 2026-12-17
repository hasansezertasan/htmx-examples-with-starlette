# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
# Copyright (C) 2024 <hasansezertasan@gmail.com>
"""Inline Validation Example Routes."""

import regex
from asgi_htmx import HtmxRequest
from starlette.requests import Request
from starlette.responses import HTMLResponse, RedirectResponse
from starlette.routing import Route, Router

from app.templates import templates


async def index(request: HtmxRequest) -> HTMLResponse:
    """Redirects to the contact form page."""
    return RedirectResponse(url=request.url_for("inline-validation:contact"))


async def contact(request: HtmxRequest) -> HTMLResponse:
    """Returns the contact form page, for GET and POST alike."""
    return templates.TemplateResponse(
        request, "inline-validation/index.html", {"request": request}
    )


async def email(request: HtmxRequest) -> HTMLResponse:
    """Validates the email field and returns it with any error."""
    form = await request.form()
    email = form.get("email", "")
    email_error: str = None
    if not email:
        email_error = "Email is required."
    elif not regex.match(r"[^@]+@[^@]+\.[^@]+", email):
        email_error = "Please enter a valid email address"
    elif email != "test@test.com":
        email_error = "That email is already taken. Please enter another email.."
    return templates.TemplateResponse(
        request,
        "inline-validation/partials/content.html",
        {"request": request, "email": email, "email_error": email_error},
    )


router = Router(
    routes=[
        Route("/", endpoint=index, methods=["GET"], name="index"),
        Route(
            "/contact/",
            endpoint=contact,
            methods=["GET", "POST"],
            name="contact",
        ),
        Route(
            "/contact/email",
            endpoint=email,
            methods=["POST"],
            name="email",
        ),
    ]
)
