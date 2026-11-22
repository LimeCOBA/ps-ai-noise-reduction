"""Django runserver with the VideoClient TCP listener in the same process."""

import asyncio
from threading import Thread

from django.core.management.commands.runserver import Command as DjangoRunserver
from hypercorn.asyncio import serve
from hypercorn.config import Config

from api_app.tcp_server import create_video_tcp_server, serve_video_tcp


class Command(DjangoRunserver):
    help = "Starts Django ASGI, the Gradio panel, API, and the VideoClient TCP listener."

    def inner_run(self, *args, **options):
        from config.asgi import application

        server_config = Config()
        host = f"[{self.addr}]" if ":" in self.addr else self.addr
        server_config.bind = [f"{host}:{self.port}"]
        server_config.accesslog = "-"
        server_config.errorlog = "-"

        server = create_video_tcp_server()
        listener = Thread(
            target=serve_video_tcp,
            args=(server,),
            name="video-tcp-listener",
            daemon=True,
        )
        listener.start()
        self.stdout.write(
            f"Video TCP listener on {server.server_address[0]}:{server.server_address[1]}"
        )
        try:
            # Hypercorn installs signal handlers by default. Django's autoreloader
            # runs inner_run in a worker thread, where signal handlers are illegal
            # on Windows. An explicit trigger disables Hypercorn's signal setup.
            stop = asyncio.Event()
            asyncio.run(serve(application, server_config, shutdown_trigger=stop.wait))
        except KeyboardInterrupt:
            return
        finally:
            server.shutdown()
            server.server_close()
