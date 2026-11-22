from io import BytesIO
from unittest.mock import patch

from django.test import SimpleTestCase
from PIL import Image

from api_app.management.commands.runserver import Command
from api_app.state import save_frame
from api_app.tcp_server import VideoFrameHandler


class FrameProtocolTests(SimpleTestCase):
    def setUp(self):
        self.metadata = {
            "version": 1,
            "type": "frame",
            "function": "process_frame",
            "width": 2,
            "height": 1,
            "pixel_format": "RGB24",
            "fps": 15,
            "payload_bytes": 6,
        }

    def test_decodes_rgb24_payload_to_pillow_image(self):
        image = VideoFrameHandler._decode_frame(
            self.metadata, bytes([255, 0, 0, 0, 255, 0])
        )
        self.assertEqual(image.mode, "RGB")
        self.assertEqual(image.size, (2, 1))
        self.assertEqual(image.getpixel((0, 0)), (255, 0, 0))
        self.assertEqual(image.getpixel((1, 0)), (0, 255, 0))

    def test_rejects_payload_length_mismatch(self):
        with self.assertRaisesRegex(ValueError, "payload size"):
            VideoFrameHandler._payload_size({**self.metadata, "payload_bytes": 5})

    def test_rejects_unsupported_format_and_function(self):
        with self.assertRaisesRegex(ValueError, "Only RGB24"):
            VideoFrameHandler._payload_size(
                {**self.metadata, "pixel_format": "BMP"}
            )
        with self.assertRaisesRegex(ValueError, "Unsupported frame function"):
            VideoFrameHandler._payload_size(
                {**self.metadata, "function": "eval"}
            )


class FrameApiTests(SimpleTestCase):
    def test_latest_frame_is_returned_as_bitmap(self):
        image = Image.new("RGB", (3, 2), "red")
        save_frame(image, {"sequence": 7, "fps": 15})

        response = self.client.get("/api/frame/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "image/bmp")
        decoded = Image.open(BytesIO(response.content))
        self.assertEqual(decoded.format, "BMP")
        self.assertEqual(decoded.size, (3, 2))

    def test_latest_frame_returns_404_before_first_frame(self):
        from api_app import state

        with patch.object(state, "_latest_frame", None):
            response = self.client.get("/api/frame/")
        self.assertEqual(response.status_code, 404)


class RunserverSignalTests(SimpleTestCase):
    @patch("api_app.management.commands.runserver.Thread")
    @patch("api_app.management.commands.runserver.create_video_tcp_server")
    @patch("api_app.management.commands.runserver.asyncio.run")
    @patch("api_app.management.commands.runserver.serve")
    def test_hypercorn_gets_shutdown_trigger_in_autoreloader_thread(
        self, serve_mock, run_mock, server_factory, thread_factory
    ):
        server = server_factory.return_value
        server.server_address = ("127.0.0.1", 9000)
        run_mock.side_effect = lambda coroutine: coroutine.close()
        command = Command()
        command.addr = "127.0.0.1"
        command.port = "8000"

        command.inner_run()

        args, kwargs = serve_mock.call_args
        self.assertEqual(len(args), 2)
        self.assertTrue(callable(kwargs["shutdown_trigger"]))
        thread_factory.return_value.start.assert_called_once()
        server.shutdown.assert_called_once()
        server.server_close.assert_called_once()
