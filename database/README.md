# Smart Bill Splitter database

This folder contains the MySQL 8.x schema and fictional development data for Smart Bill Splitter. It supports temporary bill creation without user accounts: a payer uploads a TNG QR image and receipt, assigns people to receipt items, and reviews payment submissions through unique payment links.

## Requirements

- MySQL 8.0 or later
- InnoDB support
- `utf8mb4` character set

No MySQL database is created by these scripts. Create and select one first:

```sql
CREATE DATABASE smart_bill_splitter CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
USE smart_bill_splitter;
```

Run the schema, then the fictional seed data:

```bash
mysql -u YOUR_USER -p smart_bill_splitter < schema.sql
mysql -u YOUR_USER -p smart_bill_splitter < seed.sql
```

To reset a development database, run the scripts in this order:

```bash
mysql -u YOUR_USER -p smart_bill_splitter < drop.sql
mysql -u YOUR_USER -p smart_bill_splitter < schema.sql
mysql -u YOUR_USER -p smart_bill_splitter < seed.sql
```

## Tables

| Table | Purpose |
| --- | --- |
| `bills` | A payer-created bill, its management token, QR image path, totals, and settlement state. |
| `receipts` | The receipt upload and OCR metadata for a bill. One receipt belongs to one bill. |
| `bill_items` | Individually priced receipt items belonging to a bill. |
| `bill_people` | People included in a particular bill; these are not application user accounts. |
| `item_assignments` | The many-to-many link between items and people, including a weight for unequal splits. |
| `payment_links` | One unique payment token and calculated amount owed for each bill person. |
| `payments` | The current payment submission and review status for a payment link. |

## Relationships

```text
bills
├── receipts                 (one bill → one receipt)
├── bill_items               (one bill → many items)
│   └── item_assignments     (each item → many people)
├── bill_people              (one bill → many people)
│   ├── item_assignments     (each person → many items)
│   └── payment_links        (one person → one payment link)
│       └── payments         (one link → one current payment record)
```

`bills.all_paid_at` can be set when every related `payments.payment_status` is `CONFIRMED`; until then it remains `NULL`. The bill's management token is the opaque identifier used to access the bill later. Payment pages use a payment token to find the person, their amount, and the payer QR image through the linked bill.

## Development rules

- Never store passwords: this project has no login or registration system.
- Never store payment card or bank-account details. Store only payment proof paths and review state when needed.
- Use `DECIMAL` for every monetary value; never use `FLOAT` or `DOUBLE` for money.
- Never store multiple IDs in one column. Use `item_assignments` for the item/person many-to-many relationship.
- Use foreign keys for all table relationships and preserve the dependency order in `drop.sql`.
- Seed data is fictional and uses placeholder upload paths only.
