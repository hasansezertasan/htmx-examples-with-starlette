# Copyright 2024 Hasan Sezer Taşan <hasansezertasan@gmail.com>
# Copyright (C) 2024 <hasansezertasan@gmail.com>
"""Application Building Blocks."""

from pathlib import Path

from asgi_htmx import HtmxMiddleware
from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.routing import Mount

from app.logger import logger
from app.middlewares.htmx_logging import HTMXLoggingMiddleware
from app.routers import (
    bulk_update,
    click_to_edit,
    click_to_load,
    confirm_click_custom,
    confirm_javascript_swal,
    delete_row,
    dialogs,
    edit_row,
    hx_swap_afterbegin,
    hx_swap_afterend,
    hx_swap_beforebegin,
    hx_swap_beforeend,
    hx_swap_inner_html,
    hx_swap_outer_html,
    infinite_scroll,
    inline_validation,
    lazy_load,
    modal_picocss,
    popover_picocss,
    root,
)
from app.static import statics

basedir = Path(__file__).resolve().parent

app = Starlette(
    debug=True,
    middleware=[
        Middleware(HtmxMiddleware),
        Middleware(HTMXLoggingMiddleware, logger=logger),
    ],
    routes=[
        Mount(
            path="/static",
            app=statics,
            name="static",
        ),
        Mount(
            path="/click-to-edit",
            app=click_to_edit.router,
            name="click-to-edit",
        ),
        Mount(
            path="/bulk-update",
            app=bulk_update.router,
            name="bulk-update",
        ),
        Mount(
            path="/click-to-load",
            app=click_to_load.router,
            name="click-to-load",
        ),
        Mount(
            path="/delete-row",
            app=delete_row.router,
            name="delete-row",
        ),
        Mount(
            path="/edit-row",
            app=edit_row.router,
            name="edit-row",
        ),
        Mount(
            path="/lazy-load",
            app=lazy_load.router,
            name="lazy-load",
        ),
        Mount(
            path="/inline-validation",
            app=inline_validation.router,
            name="inline-validation",
        ),
        Mount(
            path="/infinite-scroll",
            app=infinite_scroll.router,
            name="infinite-scroll",
        ),
        Mount(
            path="/dialogs",
            app=dialogs.router,
            name="dialogs",
        ),
        Mount(
            path="/modal-picocss",
            app=modal_picocss.router,
            name="modal-picocss",
        ),
        Mount(
            path="/popover-picocss",
            app=popover_picocss.router,
            name="popover-picocss",
        ),
        Mount(
            path="/confirm-click-custom",
            app=confirm_click_custom.router,
            name="confirm-click-custom",
        ),
        Mount(
            path="/confirm-javascript",
            app=confirm_javascript_swal.router,
            name="confirm-javascript",
        ),
        Mount(
            path="/hx-swap-inner-html",
            app=hx_swap_inner_html.router,
            name="hx-swap-inner-html",
        ),
        Mount(
            path="/hx-swap-outer-html",
            app=hx_swap_outer_html.router,
            name="hx-swap-outer-html",
        ),
        Mount(
            path="/hx-swap-beforebegin",
            app=hx_swap_beforebegin.router,
            name="hx-swap-beforebegin",
        ),
        Mount(
            path="/hx-swap-afterend",
            app=hx_swap_afterend.router,
            name="hx-swap-afterend",
        ),
        Mount(
            path="/hx-swap-afterbegin",
            app=hx_swap_afterbegin.router,
            name="hx-swap-afterbegin",
        ),
        Mount(
            path="/hx-swap-beforeend",
            app=hx_swap_beforeend.router,
            name="hx-swap-beforeend",
        ),
        Mount(
            path="/",
            app=root.router,
        ),
    ],
)
