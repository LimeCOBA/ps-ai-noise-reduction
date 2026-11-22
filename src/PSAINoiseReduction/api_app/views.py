from io import BytesIO

from django.http import HttpResponse, JsonResponse

from .state import read_frame, stream_status


def status(request):
    return JsonResponse(stream_status())


def latest_frame(request):
    snapshot = read_frame()
    if snapshot.image is None:
        return JsonResponse({"error": "No frame received yet"}, status=404)
    buffer = BytesIO()
    snapshot.image.save(buffer, format="BMP")
    response = HttpResponse(buffer.getvalue(), content_type="image/bmp")
    response["Cache-Control"] = "no-store"
    if snapshot.metadata:
        response["X-Frame-Sequence"] = str(snapshot.metadata.get("sequence", ""))
    return response
