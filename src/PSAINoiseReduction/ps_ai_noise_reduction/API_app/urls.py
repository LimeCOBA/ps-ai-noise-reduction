from django.http import JsonResponse
from django.urls import path

from core.processing import process


def process_view(request):
    source = request.GET.get("source", "")
    prompt = request.GET.get("prompt", "")

    result = process(source, prompt)

    return JsonResponse({
        "result": result,
    })


urlpatterns = [
    path("process/", process_view),
]