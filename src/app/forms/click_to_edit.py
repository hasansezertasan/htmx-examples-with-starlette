# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
# Copyright (C) 2024 <hasansezertasan@gmail.com>
"""Click To Edit Example Forms."""

from starlette_wtf import StarletteForm
from wtforms import EmailField, StringField


class ClickToEdit(StarletteForm):  # type: ignore[misc]  # starlette-wtf is untyped
    """Click To Edit Form."""

    first_name = StringField(
        "First Name", render_kw={"placeholder": "First Name", "disabled": True}
    )
    last_name = StringField(
        "Last Name", render_kw={"placeholder": "Last Name", "disabled": True}
    )
    email = EmailField("Email", render_kw={"placeholder": "Email", "disabled": True})
