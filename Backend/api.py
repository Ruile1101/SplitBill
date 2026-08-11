import os
import tempfile

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from ocr import scan_bill
from receipt_parser import parse_receipt


ALLOWED_CONTENT_TYPES = {
    "image/jpeg",
    "image/jpg",
    "image/png"
}

MAX_UPLOAD_BYTES = 8 * 1024 * 1024

FRONTEND_DIR = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "..",
    "frontend"
)


app = FastAPI(title="SmartSplit OCR API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)


def build_response(receipt, file_name):
    """Shape the parsed receipt into the JSON the frontend renders."""

    items = []

    for item in receipt["items"]:

        price = item["price"]

        if price is None:
            continue

        items.append({
            "name": item["name"],
            "price": round(float(price), 2)
        })

    subtotal = receipt["subtotal"]

    if subtotal is None:
        subtotal = round(
            sum(item["price"] for item in items),
            2
        )

    return {
        "source": "ocr",
        "ocr_status": "COMPLETED",
        "file_name": file_name,
        "merchant_name": receipt["merchant"] or "Unknown Merchant",
        "location": receipt["location"],
        "date": receipt["date"],
        "items": items,
        "subtotal": subtotal,
        "service_charge": receipt["service_charge"] or 0.0,
        "service_charge_rate": receipt["service_charge_rate"],
        "tax": receipt["service_tax"] or 0.0,
        "tax_rate": receipt["service_tax_rate"],
        "total": receipt["total"] or receipt["calculated_total"] or subtotal,
        "calculated_total": receipt["calculated_total"],
        "total_verified": receipt["total_verified"]
    }


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/scan")
async def scan(receipt: UploadFile = File(...)):

    if receipt.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=415,
            detail="Upload a JPG, JPEG, or PNG receipt image."
        )

    content = await receipt.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="The uploaded receipt image is empty."
        )

    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=413,
            detail="The receipt image must be smaller than 8 MB."
        )

    suffix = os.path.splitext(receipt.filename or "")[1] or ".jpg"

    with tempfile.NamedTemporaryFile(
        suffix=suffix,
        delete=False
    ) as temporary_file:

        temporary_file.write(content)
        image_path = temporary_file.name

    try:
        results = scan_bill(image_path)
        parsed = parse_receipt(results)
    finally:
        os.unlink(image_path)

    return build_response(parsed, receipt.filename)


# Serving the pages from this app means the browser talks to the same origin,
# so no separate web server is needed. Mounted last so /api/* keeps priority.
if os.path.isdir(FRONTEND_DIR):

    app.mount(
        "/",
        StaticFiles(directory=FRONTEND_DIR, html=True),
        name="frontend"
    )
