# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
# Copyright (C) 2024 <hasansezertasan@gmail.com>
"""Static Files Application Module."""

from starlette.staticfiles import StaticFiles

from htmx_examples_with_starlette.config import basedir

statics = StaticFiles(directory=basedir / "static")
