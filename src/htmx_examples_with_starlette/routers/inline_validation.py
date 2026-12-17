# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
# Copyright (C) 2024 <hasansezertasan@gmail.com>
"""Inline Validation Example Routes."""

import regex
from asgi_htmx import HtmxRequest
from starlette.responses import HTMLResponse, RedirectResponse
from starlette.routing import Route, Router

from htmx_examples_with_starlette.templates import templates

__all__ = ["contact", "email", "index"]


async def index(request: HtmxRequest) -> RedirectResponse:
    """Redirects to the contact form page.

    Returns:
        A redirect to the contact form.
    """
    return RedirectResponse(url=request.url_for("inline-validation:contact"))


async def contact(request: HtmxRequest) -> HTMLResponse:
    """Returns the contact form page, for GET and POST alike.

    Returns:
        The contact form page.
    """
    return templates.TemplateResponse(
        request, "inline-validation/index.html", {"request": request}
    )


async def email(request: HtmxRequest) -> HTMLResponse:
    """Validates the email field and returns it with any error.

    Returns:
        The email field, with the validation error if there is one.
    """
    form = await request.form()
    value = form.get("email", "")
    # A file upload in the email field counts as no email at all.
    address = value if isinstance(value, str) else ""
    email_error: str | None = None
    if not address:
        email_error = "Email is required."
    # types-regex leaves the `timeout` parameter untyped.
    elif not regex.match(r"[^@]+@[^@]+\.[^@]+", address):  # pyright: ignore[reportUnknownMemberType]
        email_error = "Please enter a valid email address"
    elif address != "test@test.com":
        email_error = "That email is already taken. Please enter another email.."
    return templates.TemplateResponse(
        request,
        "inline-validation/partials/content.html",
        {"request": request, "email": address, "email_error": email_error},
    )


router = Router(
    routes=[
        Route("/", endpoint=index, methods=["GET"], name="index"),
        Route("/contact/", endpoint=contact, methods=["GET", "POST"], name="contact"),
        Route("/contact/email", endpoint=email, methods=["POST"], name="email"),
    ]
)
