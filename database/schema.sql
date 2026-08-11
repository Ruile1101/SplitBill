-- Smart Bill Splitter schema (MySQL 8.x)
-- Run this script after selecting the target database.

CREATE TABLE IF NOT EXISTS bills (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    bill_code VARCHAR(32) NOT NULL,
    management_token CHAR(36) NOT NULL,
    payer_name VARCHAR(150) NOT NULL,
    payer_qr_code_path VARCHAR(500) NOT NULL,
    status ENUM('DRAFT', 'OPEN', 'SETTLED', 'ARCHIVED') NOT NULL DEFAULT 'DRAFT',
    subtotal_amount DECIMAL(12,2) NOT NULL DEFAULT 0.00,
    service_charge_amount DECIMAL(12,2) NOT NULL DEFAULT 0.00,
    tax_amount DECIMAL(12,2) NOT NULL DEFAULT 0.00,
    total_amount DECIMAL(12,2) NOT NULL DEFAULT 0.00,
    all_paid_at DATETIME NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_bills_bill_code (bill_code),
    UNIQUE KEY uq_bills_management_token (management_token),
    KEY idx_bills_status (status),
    KEY idx_bills_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS receipts (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    bill_id BIGINT UNSIGNED NOT NULL,
    receipt_image_path VARCHAR(500) NOT NULL,
    merchant_name VARCHAR(200) NULL,
    receipt_number VARCHAR(100) NULL,
    ocr_status ENUM('PENDING', 'COMPLETED', 'FAILED', 'REVIEWED') NOT NULL DEFAULT 'PENDING',
    ocr_raw_text MEDIUMTEXT NULL,
    ocr_processed_at DATETIME NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_receipts_bill_id (bill_id),
    KEY idx_receipts_ocr_status (ocr_status),
    CONSTRAINT fk_receipts_bill
        FOREIGN KEY (bill_id) REFERENCES bills (id)
        ON DELETE CASCADE ON UPDATE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS bill_items (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    bill_id BIGINT UNSIGNED NOT NULL,
    item_name VARCHAR(255) NOT NULL,
    item_price DECIMAL(12,2) NOT NULL,
    sort_order INT UNSIGNED NOT NULL DEFAULT 0,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    KEY idx_bill_items_bill_id (bill_id),
    CONSTRAINT fk_bill_items_bill
        FOREIGN KEY (bill_id) REFERENCES bills (id)
        ON DELETE CASCADE ON UPDATE RESTRICT,
    CONSTRAINT chk_bill_items_nonnegative_price CHECK (item_price >= 0.00)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS bill_people (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    bill_id BIGINT UNSIGNED NOT NULL,
    person_name VARCHAR(150) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_bill_people_name (bill_id, person_name),
    KEY idx_bill_people_bill_id (bill_id),
    CONSTRAINT fk_bill_people_bill
        FOREIGN KEY (bill_id) REFERENCES bills (id)
        ON DELETE CASCADE ON UPDATE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS item_assignments (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    bill_item_id BIGINT UNSIGNED NOT NULL,
    bill_person_id BIGINT UNSIGNED NOT NULL,
    share_weight DECIMAL(12,4) NOT NULL DEFAULT 1.0000,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_item_assignments_item_person (bill_item_id, bill_person_id),
    KEY idx_item_assignments_person_id (bill_person_id),
    CONSTRAINT fk_item_assignments_item
        FOREIGN KEY (bill_item_id) REFERENCES bill_items (id)
        ON DELETE CASCADE ON UPDATE RESTRICT,
    CONSTRAINT fk_item_assignments_person
        FOREIGN KEY (bill_person_id) REFERENCES bill_people (id)
        ON DELETE CASCADE ON UPDATE RESTRICT,
    CONSTRAINT chk_item_assignments_positive_weight CHECK (share_weight > 0.0000)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS payment_links (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    bill_person_id BIGINT UNSIGNED NOT NULL,
    payment_token CHAR(36) NOT NULL,
    amount_owed DECIMAL(12,2) NOT NULL,
    generated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    expires_at DATETIME NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_payment_links_person (bill_person_id),
    UNIQUE KEY uq_payment_links_token (payment_token),
    KEY idx_payment_links_expires_at (expires_at),
    CONSTRAINT fk_payment_links_person
        FOREIGN KEY (bill_person_id) REFERENCES bill_people (id)
        ON DELETE CASCADE ON UPDATE RESTRICT,
    CONSTRAINT chk_payment_links_nonnegative_amount CHECK (amount_owed >= 0.00)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE IF NOT EXISTS payments (
    id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
    payment_link_id BIGINT UNSIGNED NOT NULL,
    payment_status ENUM('PENDING', 'SUBMITTED', 'CONFIRMED', 'REJECTED') NOT NULL DEFAULT 'PENDING',
    amount_paid DECIMAL(12,2) NOT NULL DEFAULT 0.00,
    payment_proof_path VARCHAR(500) NULL,
    submitted_at DATETIME NULL,
    reviewed_at DATETIME NULL,
    review_note VARCHAR(500) NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_payments_payment_link (payment_link_id),
    KEY idx_payments_status (payment_status),
    KEY idx_payments_submitted_at (submitted_at),
    CONSTRAINT fk_payments_payment_link
        FOREIGN KEY (payment_link_id) REFERENCES payment_links (id)
        ON DELETE CASCADE ON UPDATE RESTRICT,
    CONSTRAINT chk_payments_nonnegative_amount CHECK (amount_paid >= 0.00)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
