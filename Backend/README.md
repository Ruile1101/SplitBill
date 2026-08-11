# SmartSplit OCR backend

PaddleOCR receipt scanner exposed as an HTTP API, which also serves the frontend
pages so everything runs from one command.

## Setup

```bash
cd Backend
python -m venv venv
venv\Scripts\activate          # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
cd Backend
python run_api.py
```

Then open <http://localhost:8000/> — the frontend is served from the same
address, so no second web server and no CORS setup are needed.

`uvicorn api:app --port 8000` works too, but only when the working directory is
`Backend`; `run_api.py` has no such requirement.

## Endpoints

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

The first scan is slow because PaddleOCR downloads its models.

## Pointing the frontend elsewhere

`frontend/config.js` defaults to the page's own origin. Override it by opening
any page with `?api=https://your-host:8000`.

`main.py` remains the standalone desktop scanner and is unrelated to the API.
