"""Feed the browser a continuous WebM stream with bounded encoder buffering."""
import asyncio
from contextlib import suppress

import imageio_ffmpeg
from django.conf import settings
from django.http import StreamingHttpResponse

from .state import read_frame


async def chunks(source=False):
    while True:
        frame, metadata, *_ = read_frame(source=source)
        if frame is not None:
            break
        await asyncio.sleep(0.1)

    size = frame.size
    fps = metadata["fps"]
    proc = await asyncio.create_subprocess_exec(
        imageio_ffmpeg.get_ffmpeg_exe(), "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{size[0]}x{size[1]}",
        "-r", str(fps), "-i", "pipe:0", "-an", "-c:v", "libvpx",
        "-deadline", "realtime", "-cpu-used", "8", "-lag-in-frames", "0",
        "-pix_fmt", "yuv420p", "-g", str(max(1, round(fps))),
        "-cluster_time_limit", str(settings.VIDEO_CLUSTER_MS),
        "-live", "1", "-flush_packets", "1", "-f", "webm", "pipe:1",
        stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
    )

    async def feed():
        while True:
            current = read_frame(source=source).image
            if current.size != size:
                current = current.resize(size)
            proc.stdin.write(current.tobytes())
            await proc.stdin.drain()
            await asyncio.sleep(1 / fps)

    writer = asyncio.create_task(feed())
    try:
        while data := await proc.stdout.read(65536):
            yield data
    finally:
        writer.cancel()
        if proc.returncode is None:
            with suppress(ProcessLookupError):
                proc.kill()
        with suppress(asyncio.CancelledError, BrokenPipeError, ConnectionResetError):
            await writer
        await proc.communicate()


async def live_video(request, source=False):
    response = StreamingHttpResponse(chunks(source), content_type="video/webm")
    response["Cache-Control"] = "no-store"
    response["Accept-Ranges"] = "none"
    return response
