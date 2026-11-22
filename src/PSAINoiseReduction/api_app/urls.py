from django.urls import path

from .live import live_video
from . import views

app_name = "api_app"
urlpatterns = [
    path("source.webm", live_video, {"source": True}, name="source-video"),
    path("live.webm", live_video),
    path("status/", views.status, name="status"),
    path("frame/", views.latest_frame, name="latest-frame"),
]
