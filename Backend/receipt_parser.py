import re

# ============================================================
# BASIC TEXT HELPERS
# ============================================================

def clean_text(text):

    if not text:
        return ""

    return text.strip()

# ============================================================
# OCR TEXT NORMALIZATION
# ============================================================



def normalize_ocr_text(text):
    """
    Normalize common OCR mistakes without changing
    the original meaning.
    """

    if not text:
        return ""

    text = text.strip()

    # Remove repeated spaces
    text = re.sub(r"\s+", " ", text)

    # Common OCR replacements
    replacements = {
        "R M": "RM",
        "r m": "RM",
        "Rm": "RM",

        "servce": "service",
        "servlce": "service",
        "servic": "service",

        "subtotaI": "subtotal",
        "subtota1": "subtotal",

        "totaI": "total",
        "tota1": "total",

        "SSTI": "SST",
        "SsT": "SST",

        "masterard": "mastercard",
    }

    for old, new in replacements.items():
        text = text.replace(old, new)

    return text

# ============================================================
# BASIC HELPERS
# ============================================================

def normalize_price_text(text):

    if not text:
        return ""

    text = text.upper().strip()

    # Remove RM
    text = text.replace("RM", "")

    # OCR corrections
    text = text.replace("O", "0")
    text = text.replace("I", "1")
    text = text.replace("L", "1")

    # Remove spaces
    text = text.replace(" ", "")

    # Remove common currency symbols
    text = text.replace("$", "")
    text = text.replace(":", "")

    return text.strip()


def is_price(text):

    text = normalize_price_text(text)

    if not text:
        return False

    # Normal price
    if re.fullmatch(
        r"\d+(?:\.\d{1,2})?",
        text
    ):
        return True

    # OCR sometimes reads RM0.00 as 00
    if text in {
        "00",
        "000",
        "0",
        "0.0",
        "0.00"
    }:
        return True

    return False


def extract_price(text):

    text = normalize_price_text(text)

    if not text:
        return None

    if text in {
        "00",
        "000",
        "0",
        "0.0",
        "0.00"
    }:
        return 0.00

    match = re.fullmatch(
        r"\d+(?:\.\d{1,2})?",
        text
    )

    if match:
        return round(
            float(match.group()),
            2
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

    normalized_results = []

    for item in results:

        new_item = item.copy()

        new_item["text"] = normalize_ocr_text(
            item["text"]
        )

        normalized_results.append(new_item)

    return sorted(
        normalized_results,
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
        "mall",
        "shopping",
        "jalan",
        "road",
        "street",

        # Telephone
        "tel:",
        "tel ",
        "phone",
        "mobile",

        # Receipt information
        "receipt",
        "invoice",
        "invoice no",
        "receipt no",
        "order no",
        "order #",
        "table",
        "tbl",
        "cashier",
        "terminal",
        "pos",

        # Dining
        "eat-in",
        "dine-in",
        "takeaway",
        "take away",

        # Payment
        "credit",
        "debit",
        "mastercard",
        "visa",
        "cash",
        "qrpay",
        "tng",
        "touch n go",

        # Footer
        "thank you",
        "feedback",
        "http",
        "www.",
        "einvoice",
        "scan the qr",

        # Company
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

TOTAL_KEYWORDS = [
    "grand total",
    "total amount",
    "amount due",
    "amount payable",
    "net total",
    "total due",
    "payable",
    "total"
]

def find_total(results):

    candidates = []

    for i, item in enumerate(results):

        text = item["text"].lower()

        # Ignore payment summary
        if "total(rm)" in text:
            continue

        matched_keyword = None

        for keyword in TOTAL_KEYWORDS:

            if keyword in text:
                matched_keyword = keyword
                break

        if matched_keyword is None:
            continue

        # -----------------------------------------
        # Case 1:
        # TOTAL
        # RM20.90
        # -----------------------------------------

        for next_item in results[
            i + 1:i + 8
        ]:

            next_text = next_item["text"]

            if not is_price(next_text):
                continue

            value = extract_price(
                next_text
            )

            if value is None or value <= 0:
                continue

            candidates.append({
                "value": value,
                "priority": 2,
                "y": get_center_y(next_item)
            })

        # -----------------------------------------
        # Case 2:
        # TOTAL RM20.90
        # -----------------------------------------

        value = extract_price(text)

        if value is not None and value > 0:

            candidates.append({
                "value": value,
                "priority": 3,
                "y": get_center_y(item)
            })

    # ---------------------------------------------
    # Payment section fallback
    # ---------------------------------------------

    for i, item in enumerate(results):

        text = item["text"].lower()

        if (
            "master" in text
            or "credit" in text
            or "debit" in text
            or "visa" in text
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
                            "priority": 1,
                            "y": get_center_y(
                                previous_item
                            )
                        })

                        break

    if not candidates:
        return None

    # Prefer explicit total keyword
    candidates.sort(
        key=lambda x: (
            x["priority"],
            x["value"]
        ),
        reverse=True
    )

    return candidates[0]["value"]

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

    candidates = []

    for index, item in enumerate(results):

        text = clean_text(
            item["text"]
        )

        if not text:
            continue

        # Only inspect the upper part
        # of the receipt
        if index > min(15, len(results)):
            break

        lower = text.lower()

        # Ignore obvious metadata
        if is_header_or_metadata(text):
            continue

        # Ignore prices
        if is_price(text):
            continue

        # Ignore dates
        if re.search(
            r"\d{1,4}[-/]\d{1,2}[-/]\d{1,4}",
            text
        ):
            continue

        # Need letters
        if not re.search(
            r"[A-Za-z]",
            text
        ):
            continue

        # Ignore very long address-like lines
        if len(text) > 50:
            continue

        candidates.append(text)

    if not candidates:
        return None

    # Usually the first meaningful line
    # is the merchant
    return candidates[0]


# ============================================================
# EXTRACT LOCATION
# ============================================================

def find_location(results):

    location_keywords = [
        "pavilion",
        "pavillion",
        "mall",
        "shopping",
        "jalan",
        "road",
        "street",
        "branch",
        "outlet"
    ]

    for item in results:

        text = clean_text(
            item["text"]
        )

        lower = text.lower()

        for keyword in location_keywords:

            if keyword in lower:

                return text

    return None


# ============================================================
# EXTRACT DATE
# ============================================================

def find_date(results):

    patterns = [

        r"\d{4}[-/]\d{1,2}[-/]\d{1,2}",

        r"\d{1,2}[-/]\d{1,2}[-/]\d{4}",

        r"\d{1,2}[-/]\d{1,2}[-/]\d{2}"
    ]

    for item in results:

        text = item["text"]

        for pattern in patterns:

            match = re.search(
                pattern,
                text
            )

            if match:
                return match.group()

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

def classify_item_type(
    item_name,
    price,
    previous_item=None
):
    """
    Classify receipt items.

    Types:
    - item
    - included
    - addon
    """

    name = item_name.lower()

    # ------------------------------------------------
    # RM0.00 items are usually included components
    # of a set / meal.
    # ------------------------------------------------

    if price == 0.0:

        return "included"

    # ------------------------------------------------
    # Common add-on keywords
    # ------------------------------------------------

    addon_keywords = [
        "add on",
        "addon",
        "add-on",
        "extra",
        "additional",
        "upgrade"
    ]

    for keyword in addon_keywords:

        if keyword in name:
            return "addon"

    return "item"

def build_item_hierarchy(items):
    """
    Build parent/child relationships.

    A paid item followed by zero-price items
    is treated as a set/meal with included items.
    """

    result = []

    current_parent = None

    for item in items:

        # --------------------------------------------
        # Paid item
        # --------------------------------------------

        if (
            item["price"] is not None
            and item["price"] > 0
        ):

            item["type"] = "item"

            item["children"] = []

            result.append(item)

            current_parent = item

            continue

        # --------------------------------------------
        # Zero-price item
        # --------------------------------------------

        if item["price"] == 0.0:

            item["type"] = "included"

            item["included_in"] = None

            item["children"] = []

            if current_parent is not None:

                item["included_in"] = (
                    current_parent["name"]
                )

                current_parent["children"].append(
                    item
                )

            else:

                result.append(item)

    return result

# ============================================================
# EXTRACT RAW ITEM TEXT
# ============================================================

ITEM_IGNORE_KEYWORDS = [
    "subtotal",
    "service charge",
    "service tax",
    "tax",
    "sst",
    "total",
    "grand total",
    "amount due",
    "amount payable",
    "cash",
    "change",
    "payment",
    "credit",
    "debit",
    "visa",
    "mastercard"
]


def is_non_item_line(text):

    lower = text.lower()

    for keyword in ITEM_IGNORE_KEYWORDS:

        if keyword in lower:
            return True

    return False

def extract_items(results):

    item_section = find_item_section(
        results
    )

    items = []

    # Keep track of OCR price entries
    # that have already been assigned.
    used_prices = set()

    for item in item_section:

        text = clean_text(
            item["text"]
        )

        # ============================================
        # Skip empty
        # ============================================

        if not text:
            continue

        # ============================================
        # NEW:
        # Ignore subtotal / tax / total / payment
        # ============================================

        if is_non_item_line(text):
            continue

        # ============================================
        # NEW:
        # Detect item + price on SAME LINE
        #
        # Example:
        # Chicken Rice     12.90
        # Milo              5.00
        # ============================================

        line_price = extract_price_from_line(
            text
        )

        if line_price is not None:

            item_name = remove_price_from_line(
                text
            )

            if item_name:

                quantity, item_name = (
                    extract_quantity_and_name(
                        item_name
                    )
                )

                item_type = classify_item_type(
                    item_name,
                    line_price
                )

                items.append({
                    "name": item_name,
                    "quantity": quantity,
                    "price": line_price,
                    "type": item_type,
                    "bbox": item["bbox"]
                })

            continue

        # ============================================
        # Existing logic
        # ============================================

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

        # Require at least some letters
        if not re.search(
            r"[A-Za-z]",
            text
        ):
            continue

        price = find_price_for_item(
            item,
            results,
            used_prices
        )

        item_type = classify_item_type(
            text,
            price
        )

        quantity, item_name = (
            extract_quantity_and_name(
                text
            )
        )

        items.append({
            "name": item_name,
            "quantity": quantity,
            "price": price,
            "type": item_type,
            "bbox": item["bbox"]
        })

    return build_item_hierarchy(
        items
    )

def extract_quantity_and_name(text):

    # Example:
    # 2 Chicken Rice
    # 2x Chicken Rice
    # 2 x Chicken Rice

    match = re.match(
        r"^\s*(\d+)\s*[xX]?\s+(.+)$",
        text
    )

    if match:

        quantity = int(
            match.group(1)
        )

        name = match.group(2).strip()

        return quantity, name

    return 1, text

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
    results,
    used_prices=None
):
    """
    Find the price belonging to one item.

    Rules:
    1. Price must be to the right of the item.
    2. Prefer a price on the same row.
    3. If price is slightly below the item, allow it.
    4. Never reuse the same OCR price for another item.
    """

    if used_prices is None:
        used_prices = set()

    item_x = get_center_x(item)
    item_y = get_center_y(item)
    item_height = get_text_height(item)

    candidates = []

    for index, candidate in enumerate(results):

        # Do not reuse a price
        if index in used_prices:
            continue

        text = candidate["text"]

        if not is_price(text):
            continue

        price = extract_price(text)

        if price is None:
            continue

        price_x = get_center_x(candidate)
        price_y = get_center_y(candidate)

        # Price must be on the right
        if price_x <= item_x:
            continue

        y_difference = price_y - item_y

        # ------------------------------------------------
        # Price should normally be on the same row
        # or slightly below the item.
        # ------------------------------------------------

        max_vertical_distance = max(
            10,
            item_height * 1.2
        )

        if y_difference < -5:
            continue

        if y_difference > max_vertical_distance:
            continue

        candidates.append({
            "index": index,
            "price": price,
            "y_difference": y_difference
        })

    if not candidates:
        return None

    # Prefer the closest price BELOW the item.
    candidates.sort(
        key=lambda x: x["y_difference"]
    )

    best = candidates[0]

    used_prices.add(
        best["index"]
    )

    return best["price"]

def extract_price_from_line(text):

    if not text:
        return None

    # Find a price at the end of the line
    match = re.search(
        r"(?:RM\s*)?(\d+\.\d{1,2})\s*$",
        text.upper()
    )

    if match:
        return float(
            match.group(1)
        )

    return None

def remove_price_from_line(text):

    return re.sub(
        r"\s*(?:RM\s*)?\d+\.\d{1,2}\s*$",
        "",
        text,
        flags=re.IGNORECASE
    ).strip()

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

        "service_tax_rate": service_tax_rate
    }
