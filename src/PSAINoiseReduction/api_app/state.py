"""In-process state shared by TCP ingestion, Django API, core and Gradio."""

from __future__ import annotations

from threading import Lock
from typing import NamedTuple
from time import time

from PIL import Image

class FrameSnapshot(NamedTuple):
    image: Image.Image | None
    metadata: dict | None
    received_at: float | None
    frames_received: int
    last_error: str | None


_lock = Lock()
_source_frame = None
_latest_frame: Image.Image | None = None
_latest_metadata: dict | None = None
_received_at: float | None = None
_frames_received = 0
_last_error: str | None = None


def save_frame(frame: Image.Image, metadata: dict, source: Image.Image | None = None) -> None:
    global _source_frame, _latest_frame, _latest_metadata, _received_at, _frames_received, _last_error
    with _lock:
        _source_frame = (source if source is not None else frame).copy()
        _latest_frame = frame.copy()
        _latest_metadata = dict(metadata)
        _received_at = time()
        _frames_received += 1
        _last_error = None


def read_frame(source: bool = False) -> FrameSnapshot:
    with _lock:
        selected = _source_frame if source else _latest_frame
        frame = selected.copy() if selected is not None else None
        metadata = dict(_latest_metadata) if _latest_metadata is not None else None
        return FrameSnapshot(frame, metadata, _received_at, _frames_received, _last_error)


def save_error(message: str) -> None:
    global _last_error
    with _lock:
        _last_error = message


def stream_status():
    with _lock:
        metadata = dict(_latest_metadata) if _latest_metadata else None
        fps = metadata["fps"] if metadata else 15
        return {
            "connected": _received_at is not None and time() - _received_at <= max(2, 3 / fps),
            "frames_received": _frames_received,
            "last_received_at": _received_at,
            "metadata": metadata,
            "last_error": _last_error,
        }
