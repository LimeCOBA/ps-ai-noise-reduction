"""Separate entry points for browser uploads and VideoClient frames."""
from threading import Lock

from PIL import Image

from core import process_frame
from .state import save_frame

_lock = Lock()
_video_options = {}


def set_video_parameters(options: dict) -> None:
    global _video_options
    with _lock:
        _video_options = dict(options)


def process_uploaded_photo(image: Image.Image, options: dict) -> Image.Image:
    return process_frame(image.convert("RGB"), {"source": "photo", "processing": dict(options)})


def accept_video_frame(image: Image.Image, metadata: dict) -> None:
    with _lock:
        options = _video_options.copy()
    processed = process_frame(image.copy(), {**metadata, "processing": options})
    save_frame(processed, metadata, source=image)
