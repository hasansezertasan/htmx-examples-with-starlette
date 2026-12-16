# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
# Copyright (C) 2024 <hasansezertasan@gmail.com>
"""Static Files Application Module."""

from starlette.staticfiles import StaticFiles

from app.config import basedir

statics = StaticFiles(directory=basedir / "static")
