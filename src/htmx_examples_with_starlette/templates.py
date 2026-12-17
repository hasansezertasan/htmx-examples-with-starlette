# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
# Copyright (C) 2024 <hasansezertasan@gmail.com>
"""Template engine initialization."""

from starlette.templating import Jinja2Templates

from htmx_examples_with_starlette.config import basedir

templates = Jinja2Templates(directory=basedir / "templates")
