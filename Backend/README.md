# SmartSplit OCR backend

PaddleOCR receipt scanner exposed as an HTTP API for the frontend.

## Setup

```bash
cd Backend
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Run the API

```bash
uvicorn api:app --reload --port 8000
```

- `GET /api/health` — readiness check.
- `POST /api/scan` — multipart form with a `receipt` file (JPG/JPEG/PNG, max 8 MB).

Response:

```json
{
  "source": "ocr",
  "ocr_status": "COMPLETED",
  "merchant_name": "THE CHICKEN RICE SHOP",
  "items": [{ "name": "Chicken Rice", "price": 12.0 }],
  "subtotal": 41.0,
  "service_charge": 2.05,
  "service_charge_rate": 5.0,
  "tax": 2.46,
  "tax_rate": 6.0,
  "total": 45.51,
  "calculated_total": 45.51,
  "total_verified": true
}
```

## Frontend

The frontend calls `http://localhost:8000` by default (see `frontend/config.js`).
Point it elsewhere by opening any page with `?api=https://your-host:8000`.

`main.py` remains the standalone desktop scanner and is unrelated to the API.
