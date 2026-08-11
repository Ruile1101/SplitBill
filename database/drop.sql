-- Safely remove all Smart Bill Splitter project tables.
-- Run only in the intended development database.

DROP TABLE IF EXISTS payments;
DROP TABLE IF EXISTS payment_links;
DROP TABLE IF EXISTS item_assignments;
DROP TABLE IF EXISTS bill_people;
DROP TABLE IF EXISTS bill_items;
DROP TABLE IF EXISTS receipts;
DROP TABLE IF EXISTS bills;
