"""
ASGI config for config project.

It exposes the ASGI callable as a module-level variable named ``application``.

For more information on this file, see
https://docs.djangoproject.com/en/6.1/howto/deployment/asgi/
"""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')


def _load_gradio_application():
    from fastapi import FastAPI
    import gradio as gr

    from gradio_app.app import demo

    return gr.mount_gradio_app(FastAPI(), demo, path="/")


gradio_application = _load_gradio_application()
django_application = get_asgi_application()


class DjangoAndGradio:
    """Route Django and Gradio under one ASGI origin and one HTTP server."""

    async def __call__(self, scope, receive, send):
        if scope["type"] == "lifespan":
            await gradio_application(scope, receive, send)
            return
        path = scope.get("path", "/")
        if path == "/panel" or path.startswith("/panel/"):
            panel_scope = dict(scope)
            panel_path = path[len("/panel"):] or "/"
            panel_scope["path"] = panel_path
            panel_scope["root_path"] = "/panel"
            panel_scope["raw_path"] = panel_path.encode("utf-8")
            await gradio_application(panel_scope, receive, send)
            return
        await django_application(scope, receive, send)


application = DjangoAndGradio()
