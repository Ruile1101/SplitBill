import re


# ============================================================
# BASIC HELPERS
# ============================================================

def clean_text(text):
    return text.strip()


def is_price(text):

    text = text.upper()

    text = text.replace(
        "RM",
        ""
    )

    text = text.strip()

    # Normal price
    if re.fullmatch(
        r"\d+(?:\.\d{1,2})?",
        text
    ):
        return True

    # OCR sometimes reads 0.00 as 00
    if text in {
        "00",
        "000",
        "0"
    }:
        return True

    return False


def extract_price(text):

    text = text.upper()

    text = text.replace(
        "RM",
        ""
    )

    text = text.strip()

    # OCR correction
    if text in {
        "00",
        "000"
    }:
        return 0.00

    match = re.search(
        r"\d+(?:\.\d{1,2})?",
        text
    )

    if match:

        return float(
            match.group()
        )

    return None


# ============================================================
# BOUNDING BOX HELPERS
# ============================================================

def get_x(item):

    bbox = item["bbox"]

    return min(
        point[0]
        for point in bbox
    )


def get_y(item):

    bbox = item["bbox"]

    return min(
        point[1]
        for point in bbox
    )


def get_width(item):

    bbox = item["bbox"]

    xs = [
        point[0]
        for point in bbox
    ]

    return max(xs) - min(xs)


def get_height(item):

    bbox = item["bbox"]

    ys = [
        point[1]
        for point in bbox
    ]

    return max(ys) - min(ys)


# ============================================================
# SORT OCR RESULTS
# ============================================================

def sort_ocr_results(results):

    return sorted(
        results,
        key=lambda item: (
            get_y(item),
            get_x(item)
        )
    )


# ============================================================
# DETECT PHONE NUMBER
# ============================================================

def is_phone_number(text):

    pattern = r"\d{2,3}[-\s]?\d{3,4}[-\s]?\d{4}"

    return bool(
        re.search(pattern, text)
    )


# ============================================================
# DETECT HEADER / FOOTER
# ============================================================

def is_header_or_metadata(text):

    lower = text.lower()

    metadata_keywords = [

        # Location
        "pavilion",
        "pavillion",

        # Telephone
        "tel:",
        "tel ",
        "phone",

        # Receipt information
        "ss1:",
        "s1no:",
        "posno:",
        "tbl.no:",
        "rno:",
        "em#",
        "ord#",

        # Dining
        "eat-in",

        # Payment
        "credit/debit",
        "mastercard",
        "masterard",
        "cash",

        # Footer
        "thank you",
        "feedback",
        "http",
        "www.",
        "einvoice",
        "request timeline",
        "scan the qr",

        # Address-related
        "jalan",
        "road",
        "street",
        "sdn bhd",
        "sdn. bhd"
    ]

    for keyword in metadata_keywords:

        if keyword in lower:
            return True

    if is_phone_number(text):
        return True

    return False


# ============================================================
# FIND TOTAL VALUES
# ============================================================

def find_price_near_keyword(
    results,
    keywords,
    search_range=6
):

    for i, item in enumerate(results):

        text = item["text"].lower()

        found = False

        for keyword in keywords:

            if keyword in text:
                found = True
                break

        if not found:
            continue

        # Search nearby OCR results
        for next_item in results[
            i + 1:
            i + 1 + search_range
        ]:

            next_text = next_item["text"]

            if is_price(next_text):

                return extract_price(
                    next_text
                )

    return None


# ============================================================
# FIND SERVICE CHARGE
# ============================================================

def find_service_charge(results):

    for i, item in enumerate(results):

        text = item["text"].lower()

        if (
            "service" in text
            and (
                "5%" in text
                or "svc" in text
            )
        ):

            # Search nearby prices
            for next_item in results[
                i + 1:
                i + 5
            ]:

                if is_price(
                    next_item["text"]
                ):

                    return extract_price(
                        next_item["text"]
                    )

    return None


# ============================================================
# FIND SERVICE TAX
# ============================================================

def find_service_tax(results):

    for i, item in enumerate(results):

        text = item["text"].lower()

        # OCR may recognize:
        # Service Tax
        # Servce Tax
        # ServiceTax
        # SST
        # Tax

        if (
            "tax" in text
            or "sst" in text
        ):

            for next_item in results[i + 1:i + 7]:

                next_text = next_item["text"]

                # Ignore payment method text
                lower_next = next_text.lower()

                if (
                    "credit" in lower_next
                    or "debit" in lower_next
                    or "master" in lower_next
                    or "cash" in lower_next
                ):
                    continue

                if is_price(next_text):

                    value = extract_price(next_text)

                    # Tax should not normally be zero
                    if value is not None and value > 0:
                        return value

    return None


# ============================================================
# FIND TOTAL
# ============================================================

def find_total(results):

    candidates = []

    for i, item in enumerate(results):

        text = item["text"].lower()

        # Ignore "Total(RM)" payment summary
        if "total(rm)" in text:
            continue

        if "total" not in text:
            continue

        for next_item in results[
            i + 1:i + 10
        ]:

            next_text = next_item["text"]

            if not is_price(
                next_text
            ):
                continue

            value = extract_price(
                next_text
            )

            if value is None:
                continue

            # Ignore zero payment values
            if value == 0:
                continue

            candidates.append({
                "value": value,
                "y": get_center_y(
                    next_item
                )
            })

    # --------------------------------------------------------
    # Also look for a large amount immediately before
    # Mastercard / payment information.
    # --------------------------------------------------------

    for i, item in enumerate(results):

        text = item["text"].lower()

        if (
            "master" in text
            or "credit/debit" in text
        ):

            for previous_item in reversed(
                results[max(0, i - 5):i]
            ):

                if is_price(
                    previous_item["text"]
                ):

                    value = extract_price(
                        previous_item["text"]
                    )

                    if value and value > 0:

                        candidates.append({
                            "value": value,
                            "y": get_center_y(
                                previous_item
                            )
                        })

                        break

    if not candidates:
        return None

    # For receipts, the actual final total is
    # normally the largest non-zero amount
    # in this payment section.

    return max(
        candidates,
        key=lambda x: x["value"]
    )["value"]


# ============================================================
# FIND SUBTOTAL
# ============================================================

def find_subtotal(results):

    return find_price_near_keyword(
        results,
        ["subtotal"],
        search_range=5
    )


# ============================================================
# EXTRACT MERCHANT
# ============================================================

def find_merchant(results):

    for item in results:

        text = item["text"]

        upper = text.upper()

        if "CHICKEN RICE SHOP" in upper:

            return "THE CHICKEN RICE SHOP"

    return None


# ============================================================
# EXTRACT LOCATION
# ============================================================

def find_location(results):

    for item in results:

        text = item["text"]

        lower = text.lower()

        if (
            "pavilion" in lower
            or "pavillion" in lower
        ):

            return text

    return None


# ============================================================
# EXTRACT DATE
# ============================================================

def find_date(results):

    pattern = r"\d{4}-\d{2}-\d{2}"

    for item in results:

        match = re.search(
            pattern,
            item["text"]
        )

        if match:
            return item["text"]

    return None


# ============================================================
# FIND ITEM SECTION
# ============================================================

def find_item_section(results):

    start_index = 0
    end_index = len(results)

    # Find where subtotal starts
    for i, item in enumerate(results):

        if "subtotal" in item["text"].lower():

            end_index = i
            break

    # Find date / transaction section
    # and skip header information

    for i, item in enumerate(results):

        text = item["text"].lower()

        if (
            "eat-in" in text
            or "tbl.no" in text
        ):

            start_index = i + 1

    return results[
        start_index:end_index
    ]


# ============================================================
# EXTRACT RAW ITEM TEXT
# ============================================================

def extract_items(results):

    item_section = find_item_section(
        results
    )

    items = []

    for item in item_section:

        text = clean_text(
            item["text"]
        )

        # Skip empty
        if not text:
            continue

        # Skip metadata
        if is_header_or_metadata(text):
            continue

        # Skip prices
        if is_price(text):
            continue

        # Skip date
        if re.search(
            r"\d{4}-\d{2}-\d{2}",
            text
        ):
            continue

        # Skip payment-related lines
        lower = text.lower()

        if (
            "credit" in lower
            or "debit" in lower
            or "master" in lower
            or "cash" in lower
        ):
            continue

        # Skip obvious transaction IDs
        if re.fullmatch(
            r"[A-Z0-9#:/\-]+",
            text,
            re.IGNORECASE
        ):
            continue

        # Require at least some letters
        if not re.search(
            r"[A-Za-z]",
            text
        ):
            continue

        price = find_price_for_item(
        item,
        results
        )

        items.append({
            "name": text,
            "price": price,
            "type": "unknown",
            "bbox": item["bbox"]
        })

    return items

#============================================================
# EXTRACT PERCENTAGE
#============================================================
def extract_percentage(text):
    """
    Extract percentage from OCR text.

    Examples:
        Service Tax 6% -> 6.0
        Service Charge 5% -> 5.0
        SST 6% -> 6.0
    """

    match = re.search(
        r"(\d+(?:\.\d+)?)\s*%",
        text
    )

    if match:
        return float(match.group(1))

    return None

def find_service_charge_rate(results):

    for item in results:

        text = item["text"].lower()

        # Normalize common OCR mistakes
        normalized = text.replace(
            "servicelrg",
            "service charge"
        )

        normalized = normalized.replace(
            "svc chrg",
            "service charge"
        )

        normalized = normalized.replace(
            "svc chr",
            "service charge"
        )

        normalized = normalized.replace(
            "service chrg",
            "service charge"
        )

        # Direct detection
        if (
            "service charge" in normalized
            or "service chrg" in normalized
            or "svc charge" in normalized
            or "svc chrg" in normalized
        ):

            rate = extract_percentage(
                text
            )

            if rate is not None:
                return rate

    # --------------------------------------------------------
    # Fallback:
    # Look for the receipt's footer statement
    #
    # "Prices incl. 5% Svc Chrg & 6% SST"
    # --------------------------------------------------------

    for item in results:

        text = item["text"].lower()

        if (
            "svc chrg" in text
            or "svc chr" in text
            or "service charge" in text
        ):

            percentages = re.findall(
                r"(\d+(?:\.\d+)?)\s*%",
                text
            )

            if percentages:

                return float(
                    percentages[0]
                )

    return None

def find_service_tax_rate(results):

    # --------------------------------------------------------
    # 1. Look for explicit "Service Tax ... %"
    # --------------------------------------------------------

    for item in results:

        text = item["text"].lower()

        normalized = text

        # Common OCR mistakes
        normalized = normalized.replace(
            "servce tax",
            "service tax"
        )

        normalized = normalized.replace(
            "servicetax",
            "service tax"
        )

        if "service tax" in normalized:

            rate = extract_percentage(
                text
            )

            if rate is not None:
                return rate


    # --------------------------------------------------------
    # 2. Look for SST
    # --------------------------------------------------------

    for item in results:

        text = item["text"].lower()

        if "sst" in text:

            percentages = re.findall(
                r"(\d+(?:\.\d+)?)\s*%",
                text
            )

            if percentages:

                # Usually SST is the second percentage
                if len(percentages) >= 2:

                    return float(
                        percentages[-1]
                    )

                return float(
                    percentages[0]
                )


    return None

#============================================================
#   CALCULATE PERCENTAGE AMOUNT
#============================================================
def calculate_percentage_amount(
    base_amount,
    percentage
):

    if (
        base_amount is None
        or percentage is None
    ):
        return None

    return round(
        base_amount * percentage / 100,
        2
    )

#============================================================
#  GET CENTER OF BOUNDING BOX
#===========================================================
def get_center_x(item):

    bbox = item["bbox"]

    xs = [
        point[0]
        for point in bbox
    ]

    return (
        min(xs) + max(xs)
    ) / 2


def get_center_y(item):

    bbox = item["bbox"]

    ys = [
        point[1]
        for point in bbox
    ]

    return (
        min(ys) + max(ys)
    ) / 2

def get_text_height(item):

    bbox = item["bbox"]

    ys = [
        point[1]
        for point in bbox
    ]

    return max(ys) - min(ys)

#============================================================
# FIND PRICE FOR ITEM
#============================================================
def find_price_for_item(
    item,
    results
):

    item_x = get_center_x(item)
    item_y = get_center_y(item)

    item_height = get_text_height(
        item
    )

    best_price = None
    best_y_difference = None

    for candidate in results:

        text = candidate["text"]

        if not is_price(text):
            continue

        price = extract_price(text)

        if price is None:
            continue

        price_x = get_center_x(
            candidate
        )

        price_y = get_center_y(
            candidate
        )

        # Price must be to the right
        if price_x <= item_x:
            continue

        y_difference = abs(
            price_y - item_y
        )

        # ----------------------------------------------------
        # IMPORTANT:
        # Receipt rows are very close together.
        # Only accept a price if its center is
        # reasonably close to the item's center.
        # ----------------------------------------------------

        tolerance = max(
            8,
            item_height * 0.8
        )

        if y_difference > tolerance:
            continue

        if (
            best_y_difference is None
            or y_difference < best_y_difference
        ):

            best_y_difference = y_difference
            best_price = price

    return best_price


# ============================================================
# MAIN PARSER
# ============================================================

def parse_receipt(ocr_results):

    results = sort_ocr_results(
        ocr_results
    )

    subtotal = find_subtotal(
        results
    )

    service_charge_rate = find_service_charge_rate(
        results
    )

    service_tax_rate = find_service_tax_rate(
        results
    )

    # Calculate service charge from subtotal
    service_charge = calculate_percentage_amount(
        subtotal,
        service_charge_rate
    )

    # Calculate service tax from subtotal
    service_tax = calculate_percentage_amount(
        subtotal,
        service_tax_rate
    )

    detected_total = find_total(
        results
    )

    # --------------------------------------------------------
    # Calculate total
    # --------------------------------------------------------

    calculated_total = None

    if subtotal is not None:

        calculated_total = subtotal

        if service_charge is not None:
            calculated_total += service_charge

        if service_tax is not None:
            calculated_total += service_tax

        calculated_total = round(
            calculated_total,
            2
        )

    # --------------------------------------------------------
    # TOTAL VALIDATION
    # --------------------------------------------------------

    if detected_total is not None:

        total = detected_total

    else:

        total = calculated_total

    total_verified = False

    if (
        detected_total is not None
        and calculated_total is not None
    ):

        difference = abs(
            detected_total - calculated_total
        )

        if difference <= 0.02:
            total_verified = True

    # --------------------------------------------------------
    # Return receipt
    # --------------------------------------------------------

    return {

        "merchant": find_merchant(
            results
        ),

        "location": find_location(
            results
        ),

        "date": find_date(
            results
        ),

        "items": extract_items(
            results
        ),

        "subtotal": subtotal,

        "service_charge": service_charge,

        "service_tax": service_tax,

        "total": total,

        "calculated_total": calculated_total,

        "total_verified": total_verified,

        "service_charge_rate": service_charge_rate,

        "service_tax_rate": service_tax_rate,
}