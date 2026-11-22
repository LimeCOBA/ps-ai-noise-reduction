"""Настройки тестового VideoClient."""

HOST = "127.0.0.1"
PORT = 9000
WIDTH = 352
HEIGHT = 288
FPS = 15
SOCKET_TIMEOUT_SECONDS = 5
RECONNECT_DELAY_SECONDS = 2

# Источники: color_bars, image, black, capture.
FRAME_SOURCE = "color_bars"

# На текущем этапе передаётся несжатый RGB24: 352 * 288 * 3 * 15 ≈ 4.56 MB/s.
PIXEL_FORMAT = "RGB24"
PROTOCOL_VERSION = 1
FRAME_FUNCTION = "process_frame"
