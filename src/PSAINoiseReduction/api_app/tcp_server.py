"""Length-prefixed JSON + RGB24 TCP ingestion for VideoClient."""

from __future__ import annotations

import json
import socketserver
import struct

from django.conf import settings
from PIL import Image

from core import process_frame
from .state import save_error, save_frame


def _receive_exact(connection, length: int) -> bytes:
    chunks = bytearray()
    while len(chunks) < length:
        chunk = connection.recv(length - len(chunks))
        if not chunk:
            raise ConnectionError("VideoClient disconnected mid-frame")
        chunks.extend(chunk)
    return bytes(chunks)


class VideoFrameHandler(socketserver.BaseRequestHandler):
    def handle(self) -> None:
        while True:
            prefix = self.request.recv(4)
            if not prefix:
                return
            try:
                prefix += _receive_exact(self.request, 4 - len(prefix))
                metadata_length = struct.unpack("!I", prefix)[0]
                if not 1 <= metadata_length <= settings.VIDEO_MAX_METADATA_BYTES:
                    raise ValueError("Invalid metadata length")
                metadata = json.loads(_receive_exact(self.request, metadata_length))
                payload_size = self._payload_size(metadata)
                payload = _receive_exact(self.request, payload_size)
                image = self._decode_frame(metadata, payload)
                processed = process_frame(image, metadata)
                save_frame(processed, metadata)
            except (ConnectionError, OSError):
                return
            except (ValueError, TypeError, KeyError, UnicodeError, json.JSONDecodeError) as exc:
                save_error(str(exc))
                return

    @staticmethod
    def _payload_size(metadata: dict) -> int:
        if not isinstance(metadata, dict):
            raise ValueError("Frame metadata must be a JSON object")
        if metadata.get("version") != 1 or metadata.get("type") != "frame":
            raise ValueError("Unsupported frame protocol")
        if metadata.get("function") != "process_frame":
            raise ValueError("Unsupported frame function")
        if metadata.get("pixel_format") != "RGB24":
            raise ValueError("Only RGB24 is supported in functional zero")

        width, height = metadata.get("width"), metadata.get("height")
        if not isinstance(width, int) or not isinstance(height, int) or width < 1 or height < 1:
            raise ValueError("Invalid frame dimensions")
        fps = metadata.get("fps")
        if not isinstance(fps, (int, float)) or isinstance(fps, bool) or not 0 < fps <= 120:
            raise ValueError("Invalid frame rate")
        expected = width * height * 3
        if expected > settings.VIDEO_MAX_FRAME_BYTES or metadata.get("payload_bytes") != expected:
            raise ValueError("Frame payload size does not match its metadata")
        return expected

    @classmethod
    def _decode_frame(cls, metadata: dict, payload: bytes) -> Image.Image:
        expected = cls._payload_size(metadata)
        if len(payload) != expected:
            raise ValueError("Incomplete RGB24 frame")
        width, height = metadata["width"], metadata["height"]
        return Image.frombytes("RGB", (width, height), payload)


class VideoTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


def create_video_tcp_server() -> VideoTCPServer:
    return VideoTCPServer(
        (settings.VIDEO_TCP_HOST, settings.VIDEO_TCP_PORT),
        VideoFrameHandler,
    )


def serve_video_tcp(server: VideoTCPServer) -> None:
    server.serve_forever(poll_interval=0.25)
