# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
"""Tests for the example forms."""

import pytest
from wtforms import EmailField, StringField

from htmx_examples_with_starlette.forms.click_to_edit import ClickToEdit


@pytest.mark.parametrize(
    ("name", "field_class", "label"),
    [
        ("first_name", StringField, "First Name"),
        ("last_name", StringField, "Last Name"),
        ("email", EmailField, "Email"),
    ],
)
def test_click_to_edit_fields_are_read_only(
    name: str, field_class: type, label: str
) -> None:
    """Every click-to-edit field shows its label as a disabled placeholder."""
    field = getattr(ClickToEdit, name)

    assert field.field_class is field_class
    assert field.args == (label,)
    assert field.kwargs["render_kw"] == {"placeholder": label, "disabled": True}
