from django.urls import path

from .views import api_root, image_qr, text_qr, upi_qr


urlpatterns = [
    path("", api_root, name="api-root"),
    path("text/", text_qr, name="text-qr"),
    path("image/", image_qr, name="image-qr"),
    path("upi/", upi_qr, name="upi-qr"),
]
