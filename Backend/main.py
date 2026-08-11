import tkinter as tk
from tkinter import filedialog

from ocr import scan_bill
from receipt_parser import parse_receipt


# ============================================================
# SELECT IMAGE
# ============================================================

def select_bill():

    root = tk.Tk()

    root.withdraw()

    file_path = filedialog.askopenfilename(
        title="Select Bill Image",
        filetypes=[
            (
                "Image Files",
                "*.png *.jpg *.jpeg *.bmp *.webp *.tiff"
            ),
            (
                "PNG Files",
                "*.png"
            ),
            (
                "JPEG Files",
                "*.jpg *.jpeg"
            ),
            (
                "All Files",
                "*.*"
            )
        ]
    )

    root.destroy()

    return file_path


# ============================================================
# START
# ============================================================

print("================================")
print("       BILL SCANNER")
print("================================")
print()


image_path = select_bill()


# User cancelled
if not image_path:

    print("No file selected.")
    print("Bill Scanner stopped.")

    exit()


print()
print("Selected file:")
print(image_path)


# ============================================================
# OCR
# ============================================================

print()
print("Scanning bill...")
print()


results = scan_bill(
    image_path
)

results = scan_bill(image_path)


# ============================================================
# PARSE
# ============================================================

receipt = parse_receipt(
    results
)


# ============================================================
# DISPLAY
# ============================================================

print("\n========== RAW OCR ==========\n")

for item in results:
    print(
        f"{item['text']} "
        f"| confidence: {item['confidence']} "
        f"| bbox: {item['bbox']}"
    )

print("\n=============================\n")

print(
    "\n========== PARSED RECEIPT ==========\n"
)


print(
    f"Merchant      : {receipt['merchant']}"
)

print(
    f"Location      : {receipt['location']}"
)

print(
    f"Date          : {receipt['date']}"
)


print("\nItems:")


for item in receipt["items"]:

    print(
        f"  - {item['name']} "
        f"| price: {item['price']} "
        f"| type: {item['type']}"
    )


print(
    "\n-----------------------------"
)


print(
    f"Subtotal       : RM {receipt['subtotal']}"
)

print(
    f"Service Charge : "
    f"{receipt['service_charge_rate']}% "
    f"→ RM {receipt['service_charge']:.2f}"
)

print(
    f"Service Tax    : "
    f"{receipt['service_tax_rate']}% "
    f"→ RM {receipt['service_tax']:.2f}"
)

print(
    f"Printed Total  : RM {receipt['total']}"
)

print(
    f"Calculated     : RM {receipt['calculated_total']}"
)


if receipt["total_verified"]:

    print(
        "Verification   : OK"
    )

else:

    print(
        "Verification   : CHECK"
    )
