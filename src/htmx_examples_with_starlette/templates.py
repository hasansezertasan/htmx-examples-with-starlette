# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
# Copyright (C) 2024 <hasansezertasan@gmail.com>
"""Template engine initialization."""

import jinja_partials
from starlette.templating import Jinja2Templates

from htmx_examples_with_starlette.config import basedir

templates = Jinja2Templates(directory=basedir / "templates")
# Pages render their partials with `render_partial`, passing each partial
# exactly the variables it reads.
jinja_partials.register_starlette_extensions(templates)
