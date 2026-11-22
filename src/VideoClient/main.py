"""Отправляет тестовые кадры VideoClient в Django TCP-приёмник."""

from __future__ import annotations

import json
import socket
import struct
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

from PIL import Image

import config

IMAGE_PATH = "image.jpg"

COLORS = (
    (255, 255, 255),
    (255, 255, 0),
    (0, 255, 255),
    (0, 255, 0),
    (255, 0, 255),
    (255, 0, 0),
    (0, 0, 255),
)


def generate_test_frame() -> Image.Image:
    """Return a 7-bar RGB24 test image."""
    image = Image.new("RGB", (config.WIDTH, config.HEIGHT))
    pixels = image.load()
    for x in range(config.WIDTH):
        color = COLORS[min(6, x * 7 // config.WIDTH)]
        for y in range(config.HEIGHT):
            pixels[x, y] = color
    return image


def generate_frame() -> Image.Image:
    """Placeholder for a future generated frame source."""
    return Image.new("RGB", (config.WIDTH, config.HEIGHT), (0, 0, 0))


def capture_frame() -> Image.Image:
    """Placeholder for a future camera capture source."""
    return generate_frame()


def image_frame() -> Image.Image:
    path = Path(__file__).resolve().parent / IMAGE_PATH
    with Image.open(path) as original:
        return original.convert("RGB").resize(
            (config.WIDTH, config.HEIGHT), Image.Resampling.LANCZOS
        )


FRAME_SOURCES: dict[str, Callable[[], Image.Image]] = {
    "color_bars": generate_test_frame,
    "image": image_frame,
    "black": generate_frame,
    "capture": capture_frame,
}


def encode_frame(image: Image.Image, sequence: int) -> tuple[bytes, bytes]:
    image = image.convert("RGB")
    if image.size != (config.WIDTH, config.HEIGHT):
        raise ValueError("Frame dimensions must match VideoClient config")

    payload = image.tobytes()
    metadata = {
        "version": config.PROTOCOL_VERSION,
        "type": "frame",
        "function": config.FRAME_FUNCTION,
        "source": config.FRAME_SOURCE,
        "width": config.WIDTH,
        "height": config.HEIGHT,
        "pixel_format": config.PIXEL_FORMAT,
        "fps": config.FPS,
        "sequence": sequence,
        "captured_at": datetime.now(timezone.utc).isoformat(),
        "payload_bytes": len(payload),
    }
    encoded_metadata = json.dumps(metadata, separators=(",", ":")).encode("utf-8")
    return struct.pack("!I", len(encoded_metadata)) + encoded_metadata, payload


def send_frame(connection: socket.socket, image: Image.Image, sequence: int) -> None:
    header, payload = encode_frame(image, sequence)
    connection.sendall(header)
    connection.sendall(payload)


def stream() -> None:
    source = FRAME_SOURCES.get(config.FRAME_SOURCE)
    if source is None:
        raise ValueError(f"Unknown FRAME_SOURCE: {config.FRAME_SOURCE}")

    # Prepare static sources once, before entering the network retry loop.
    still = source() if config.FRAME_SOURCE in {"color_bars", "image"} else None
    sequence = 0
    interval = 1 / config.FPS
    while True:
        try:
            with socket.create_connection(
                (config.HOST, config.PORT), timeout=config.SOCKET_TIMEOUT_SECONDS
            ) as connection:
                print(f"VideoClient connected to {config.HOST}:{config.PORT}")
                while True:
                    started = time.monotonic()
                    send_frame(connection, still if still is not None else source(), sequence)
                    sequence += 1
                    time.sleep(max(0, interval - (time.monotonic() - started)))
        except (ConnectionError, OSError) as exc:
            print(f"VideoClient connection lost ({exc}); retrying")
            time.sleep(config.RECONNECT_DELAY_SECONDS)


def main() -> None:
    stream()


if __name__ == "__main__":
    main()
