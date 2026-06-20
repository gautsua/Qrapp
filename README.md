# QR Code API Backend

This project exposes a small Django REST API that generates QR codes for:

- plain text
- uploaded images, by turning the hosted image URL into a QR code
- UPI payment payloads, or a phone link when only a mobile number is supplied

## Endpoints

- `GET /api/` returns the available endpoints
- `POST /api/text/` with JSON `{ "text": "hello" }`
- `POST /api/image/` with multipart form data key `image`
- `POST /api/upi/` with JSON like `{ "upi_id": "name@bank", "name": "Name", "amount": "10", "note": "Test" }`

If you send only `mobile_number` to `/api/upi/`, the API returns a `tel:` QR instead of a payment QR. A real payment QR needs a UPI ID.

## Android Studio

Call the API from Android using Retrofit, Volley, OkHttp, or Ktor. For example, your app can:

1. Collect user input.
2. POST it to the Django API.
3. Read `qr_url` from the response.
4. Load the returned PNG URL into an `ImageView`.

## Deployment

For PythonAnywhere or another host:

1. Install the packages from `requirements.txt`.
2. Set the Django `ALLOWED_HOSTS` value to your deployed domain.
3. Run migrations if you add database models later.
4. Make sure media files are served from `/media/` in production.
