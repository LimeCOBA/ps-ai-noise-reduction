from io import BytesIO
import time

from django.http import HttpResponse, JsonResponse

from .state import read_frame


def status(request):
    _, metadata, received_at, count, error = read_frame()
    fps = metadata.get("fps", 15) if metadata else 15
    fresh = received_at is not None and (time.time() - received_at) <= max(2.0, 3.0 / fps)
    return JsonResponse(
        {
            "connected": fresh,
            "frames_received": count,
            "last_received_at": received_at,
            "metadata": metadata,
            "last_error": error,
        }
    )


def latest_frame(request):
    image, metadata, _, _, _ = read_frame()
    if image is None:
        return JsonResponse({"error": "No frame received yet"}, status=404)
    buffer = BytesIO()
    image.save(buffer, format="BMP")
    response = HttpResponse(buffer.getvalue(), content_type="image/bmp")
    response["Cache-Control"] = "no-store"
    if metadata:
        response["X-Frame-Sequence"] = str(metadata.get("sequence", ""))
    return response
