-- Fictional development data for Smart Bill Splitter.
-- Run after schema.sql in an otherwise empty development database.

START TRANSACTION;

INSERT INTO bills (
    id, bill_code, management_token, payer_name, payer_qr_code_path, status,
    subtotal_amount, service_charge_amount, tax_amount, total_amount
) VALUES (
    1, 'BILL-ABC-0001', '11111111-1111-4111-8111-111111111111', 'Mak',
    '/uploads/qr/test-payer-qr.png', 'OPEN',
    41.00, 4.10, 4.51, 49.61
);

INSERT INTO receipts (
    id, bill_id, receipt_image_path, merchant_name, receipt_number, ocr_status, ocr_raw_text, ocr_processed_at
) VALUES (
    1, 1, '/uploads/receipts/abc-restaurant-dinner.jpg', 'ABC Restaurant', 'ABC-TEST-001',
    'REVIEWED', 'Pizza RM16.00; Chicken Rice RM12.00; Coke RM5.00; French Fries RM8.00', NOW()
);

INSERT INTO bill_items (id, bill_id, item_name, item_price, sort_order) VALUES
    (1, 1, 'Pizza', 16.00, 1),
    (2, 1, 'Chicken Rice', 12.00, 2),
    (3, 1, 'Coke', 5.00, 3),
    (4, 1, 'French Fries', 8.00, 4);

INSERT INTO bill_people (id, bill_id, person_name) VALUES
    (1, 1, 'Alice'),
    (2, 1, 'Bob'),
    (3, 1, 'Charlie');

-- Pizza is shared by all three people. Coke is shared by Bob and Charlie.
INSERT INTO item_assignments (bill_item_id, bill_person_id, share_weight) VALUES
    (1, 1, 1.0000), (1, 2, 1.0000), (1, 3, 1.0000),
    (2, 1, 1.0000),
    (3, 2, 1.0000), (3, 3, 1.0000),
    (4, 2, 1.0000);

-- Amounts include each person's allocated service charge and tax.
INSERT INTO payment_links (id, bill_person_id, payment_token, amount_owed, expires_at) VALUES
    (1, 1, 'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa', 20.97, DATE_ADD(NOW(), INTERVAL 30 DAY)),
    (2, 2, 'bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb', 19.16, DATE_ADD(NOW(), INTERVAL 30 DAY)),
    (3, 3, 'cccccccc-cccc-4ccc-8ccc-cccccccccccc', 9.48, DATE_ADD(NOW(), INTERVAL 30 DAY));

INSERT INTO payments (
    payment_link_id, payment_status, amount_paid, payment_proof_path, submitted_at, reviewed_at, review_note
) VALUES
    (1, 'CONFIRMED', 20.97, '/uploads/payment-proofs/test-alice-payment.png', NOW(), NOW(), 'Payment confirmed.'),
    (2, 'SUBMITTED', 19.16, '/uploads/payment-proofs/test-bob-payment.png', NOW(), NULL, NULL),
    (3, 'PENDING', 0.00, NULL, NULL, NULL, NULL);

COMMIT;
