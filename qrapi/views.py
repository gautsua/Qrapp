import os
import uuid
from pathlib import Path
from urllib.parse import urlencode

import qrcode
from django.conf import settings
from django.core.files.storage import FileSystemStorage
from rest_framework.decorators import api_view
from rest_framework.response import Response


def _make_qr_image(payload):
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=4,
    )
    qr.add_data(payload)
    qr.make(fit=True)
    return qr.make_image(fill_color="black", back_color="white")


def _save_qr_file(payload, folder_name="qr"):
    qr_folder = os.path.join(settings.MEDIA_ROOT, folder_name)
    os.makedirs(qr_folder, exist_ok=True)

    filename = f"{uuid.uuid4()}.png"
    file_path = os.path.join(qr_folder, filename)

    image = _make_qr_image(payload)
    image.save(file_path)

    return filename


def _save_uploaded_file(uploaded_file, folder_name="uploads"):
    upload_folder = os.path.join(settings.MEDIA_ROOT, folder_name)
    os.makedirs(upload_folder, exist_ok=True)

    suffix = Path(uploaded_file.name).suffix or ".bin"
    filename = f"{uuid.uuid4()}{suffix}"
    storage = FileSystemStorage(location=upload_folder)
    return storage.save(filename, uploaded_file)


def _build_upi_payload(upi_id, name="", amount="", note="", mobile_number=""):
    if upi_id:
        params = {
            "pa": upi_id,
            "pn": name or upi_id.split("@")[0],
            "cu": "INR",
        }
        if amount:
            params["am"] = amount
        if note:
            params["tn"] = note
        return "upi://pay?" + urlencode(params)

    if mobile_number:
        return f"tel:{mobile_number}"

    return None


@api_view(["GET"])
def api_root(request):
    return Response(
        {
            "success": True,
            "endpoints": {
                "text": "/api/text/",
                "image": "/api/image/",
                "upi": "/api/upi/",
            },
        }
    )


@api_view(["POST"])
def text_qr(request):
    text = str(request.data.get("text", "")).strip()

    if not text:
        return Response({"success": False, "error": "text is required"}, status=400)

    filename = _save_qr_file(text)
    qr_url = request.build_absolute_uri(f"{settings.MEDIA_URL}qr/{filename}")

    return Response(
        {
            "success": True,
            "kind": "text",
            "payload": text,
            "qr_url": qr_url,
        }
    )


@api_view(["POST"])
def image_qr(request):
    uploaded_image = request.FILES.get("image")

    if not uploaded_image:
        return Response({"success": False, "error": "image file is required"}, status=400)

    filename = _save_uploaded_file(uploaded_image)
    image_url = request.build_absolute_uri(f"{settings.MEDIA_URL}uploads/{filename}")
    qr_filename = _save_qr_file(image_url)
    qr_url = request.build_absolute_uri(f"{settings.MEDIA_URL}qr/{qr_filename}")

    return Response(
        {
            "success": True,
            "kind": "image",
            "image_url": image_url,
            "qr_url": qr_url,
        }
    )


@api_view(["POST"])
def upi_qr(request):
    upi_id = str(request.data.get("upi_id", "")).strip()
    mobile_number = str(request.data.get("mobile_number", "")).strip()
    name = str(request.data.get("name", "")).strip()
    amount = str(request.data.get("amount", "")).strip()
    note = str(request.data.get("note", "")).strip()

    payload = _build_upi_payload(
        upi_id=upi_id,
        name=name,
        amount=amount,
        note=note,
        mobile_number=mobile_number,
    )

    if not payload:
        return Response(
            {
                "success": False,
                "error": "upi_id or mobile_number is required",
            },
            status=400,
        )

    filename = _save_qr_file(payload)
    qr_url = request.build_absolute_uri(f"{settings.MEDIA_URL}qr/{filename}")

    kind = "upi" if upi_id else "phone"

    return Response(
        {
            "success": True,
            "kind": kind,
            "payload": payload,
            "qr_url": qr_url,
        }
    )
