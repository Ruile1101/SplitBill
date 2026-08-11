# Migrations

Place future database changes in this folder as numbered SQL migration files. Keep each migration small, ordered, and reversible where practical.

Examples:

```text
001_initial_schema.sql
002_add_payment_status.sql
003_add_expense_category.sql
```

Do not add migration files until a real schema change is needed. The current baseline schema is maintained in `../schema.sql`.
