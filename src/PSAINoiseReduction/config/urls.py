from django.urls import include, path
from django.views.generic import RedirectView

urlpatterns = [
    path("", RedirectView.as_view(url="/panel/", permanent=False)),
    path("api/", include("api_app.urls")),
]
