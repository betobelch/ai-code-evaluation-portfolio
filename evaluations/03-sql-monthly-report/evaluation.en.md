# Evaluation: Monthly report query (AI-generated code)

[🇧🇷 Português](evaluation.md) · 🇺🇸 English

**Original prompt:** "write a SQL query that shows the total spent by each customer in the current month, including
customers who haven't bought anything yet."

**File under review:** `original.sql`
**Overall verdict:** The query runs without syntax errors and "looks" right, but it directly violates an explicit
requirement of the prompt (customers with no purchases) and has two business-logic bugs that inflate the report's
numbers. Score: 3/10, because a financial report with wrong numbers is worse than no report.

---

## Bugs found

### 🔴 Critical: ignores the explicit requirement "including customers who haven't bought anything yet"

```sql
FROM customers c, orders o
WHERE c.id = o.customer_id
```

This is an `INNER JOIN` disguised in old-style syntax (`FROM a, b WHERE ...`). An `INNER JOIN` only returns rows with
a match in both tables, so customers without any order **disappear from the result entirely**: exactly what the
prompt explicitly asked to include.

**Fix:** `LEFT JOIN customers → orders`, so every customer appears even without orders (with `total_spent = 0` via
`COALESCE`).

**Proof (`demo_report.py`):** the customer "Carla", who has no orders, simply does not appear in the original query's
result.

### 🔴 Critical: compares only the month and ignores the year

```sql
MONTH(o.created_at) = MONTH(CURRENT_DATE)
```

`MONTH()` extracts only the month number (1–12). An order from November 2022 has the same `MONTH()` as an order from
November 2024. The query does not filter by year, so **all history from previous years in the same month is added to
the "current month" total**. In an orders table with several years of history, this can inflate the report by orders
of magnitude.

**Fix:** compare against an explicit date range (`>= start of month` and `< start of next month`), which is also more
efficient (see the performance note below).

**Proof:** in the test dataset, a R$999 order placed in the same month LAST YEAR is wrongly added to customer "Bruno"'s
total.

### 🟠 Medium: counts cancelled/pending/refunded orders as "spent"

The query sums `total_amount` for **all** orders in the month, without filtering by `status`. A `cancelled` or
`refunded` order does not represent money the customer actually spent; including it inflates the reported total.

**Fix:** filter `status = 'paid'` (adjustable to the exact business rule; for example, report `refunded` separately
as its own metric if the finance team finds it useful, but not mixed into the same total).

**Proof:** in the test dataset, a R$30 `cancelled` order from customer "Bruno" is included in the original query's
total.

### 🟡 Low: `GROUP BY c.name` instead of `GROUP BY c.id, c.name`
If two different customers share the same name (a common situation the schema does not prevent), the original query
groups them as if they were ONE customer, adding up both their totals. In addition, some databases (Postgres, by
default) do not even accept grouping by a non-key column without also grouping by the corresponding primary key; the
query would fail with an error on those databases.

### 🟡 Low: performance, a function applied to the column prevents index use
`MONTH(o.created_at) = ...` applies a function to the `created_at` column on every row of `orders` before comparing.
That is "non-sargable": the database cannot use an index on `created_at` for this condition, forcing a full table scan
even when an index exists. Date-range comparisons (`created_at >= X AND created_at < Y`), as in the fixed version, let
the optimizer use the index normally.

---

## Good practices applied in the fix (`fixed.sql`)

- An explicit `LEFT JOIN` instead of an implicit comma join: clearer and correct for the requirement of including
  customers without orders.
- Date filter as a range (`>= start of month`, `< start of next month`): correct (accounts for the year) and sargable
  (uses the index).
- The `status = 'paid'` filter moved into the `LEFT JOIN`'s `ON` clause (not the `WHERE`). This matters: putting that
  filter in the `WHERE` would turn the `LEFT JOIN` back into something equivalent to an `INNER JOIN`, reintroducing the
  first bug.
- `GROUP BY c.id, c.name`: groups by the real primary key, avoiding collisions between duplicate names.
- `COALESCE(SUM(...), 0)`: customers without orders show `0` instead of `NULL`, friendlier for whoever consumes the
  report.

## Overall score

| Criterion | Original | Fixed |
|---|---|---|
| Meets the prompt's requirement (customers without orders) | ❌ | ✅ |
| Filters correctly by month/year | ❌ | ✅ |
| Sums only paid orders | ❌ | ✅ |
| Robust to duplicate names | ❌ | ✅ |
| Sargable / uses the index | ❌ | ✅ |

**Recommendation:** for financial and business reports, always validate AI-generated queries against a **test
dataset designed to catch these edge cases** (customer without orders, cancelled order, order from the same month in a
different year), as done in `demo_report.py`. This is exactly the kind of "silent" bug (the query runs, returns data
and looks plausible) that slips through a superficial review and only surfaces when someone notices that the report's
numbers don't add up.
