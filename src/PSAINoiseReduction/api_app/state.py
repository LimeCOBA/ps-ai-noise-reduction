"""In-process state shared by TCP ingestion, Django API, core and Gradio."""

from __future__ import annotations

from threading import Lock
from time import time

from PIL import Image

_lock = Lock()
_latest_frame: Image.Image | None = None
_latest_metadata: dict | None = None
_received_at: float | None = None
_frames_received = 0
_last_error: str | None = None


def save_frame(frame: Image.Image, metadata: dict) -> None:
    global _latest_frame, _latest_metadata, _received_at, _frames_received, _last_error
    with _lock:
        _latest_frame = frame.copy()
        _latest_metadata = dict(metadata)
        _received_at = time()
        _frames_received += 1
        _last_error = None


def read_frame() -> tuple[Image.Image | None, dict | None, float | None, int, str | None]:
    with _lock:
        frame = _latest_frame.copy() if _latest_frame is not None else None
        metadata = dict(_latest_metadata) if _latest_metadata is not None else None
        return frame, metadata, _received_at, _frames_received, _last_error


def save_error(message: str) -> None:
    global _last_error
    with _lock:
        _last_error = message
