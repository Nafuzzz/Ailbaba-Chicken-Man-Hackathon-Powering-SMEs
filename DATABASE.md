# Crumb & Co. database guide

Start with a receipt. A guest pays for a brownie box and a cookie. The bakery has **one sale** with **two lines**. A row in orders is the receipt. Two rows in order_items link it to the two products. Counting the lines as sales would double the order count.

A **primary key (PK)** identifies one row. A **foreign key (FK)** points to a row in another table. For example, order_items.order_id points to orders.id. The pair of order ID and product ID identifies a line. Increase qty for repeated products. Each product has one price and no size or flavour options.

## Try it

1. Run the README setup. Python creates demo.db beside app.py. Use fictional details only.
2. On a fresh database, ask for three brownie boxes today. The demo quantity control allows only two. Buy both. Expect one S$24 sale and zero boxes left after refreshing.
3. Run `python -m unittest` in your activated environment. The tests use separate temporary databases. See test_database.py for sample orders, including three boxes tomorrow, a failed payment and a refund.

The starter page still places a single product order as a fictional guest using the noon pickup slot. The Python functions support more than the screen. The team still needs to build the basket, payment review, tracking, owner screens, sign-in and Qwen integration. Keep this demo local.

## How tables connect

Each forked end means many. A circle means zero is allowed.

```mermaid
erDiagram
    slots ||--o{ orders : schedules
    orders ||--|{ order_items : contains
    products ||--o{ order_items : identifies
    orders ||--o{ requests : receives
    promotions ||--o{ promo_products : targets
    products ||--o{ promo_products : qualifies
```

Settings, capacity, notices and activity stand alone. Inventory lives in products because each product has one current stock count. The app stores guest details on each receipt. Keep chat in the current session only. Use one owner login with its secret outside GitHub.

## Team dictionary

Money uses whole cents. S$12 is 1200. IDs, counts, minutes, percentages and money are SQLite INTEGER values. Flags use INTEGER 0 or 1. Other values use TEXT, including phone numbers, dates (YYYY-MM-DD) and times. Required fields and exact checks are in inventory.py under SCHEMA.

| Table | Fields and meaning | Who changes it |
|---|---|---|
| products | id PK, name, cents per unit, stock ready today, minutes per unit, allergens, description, photo path, low_at warning threshold | Carlson |
| capacity | day PK, minutes remaining for advance orders. Missing day means closed for preorders. | Carlson sets it, checkout deducts it |
| settings | id PK always 1, paused flag, fee for delivery, horizon in days ahead, item_limit per basket, daily_limit in orders, stock_date of last reset | Jun Kang sets limits, Carlson handles rollover |
| slots | label PK such as 12:00, max_orders per day for this slot | Jun Kang |
| orders | id PK, token prevents duplicate checkout, tracking is a separate private link key, guest name, phone, method, address, day of fulfilment, slot FK to slots.label, paid_at Singapore timestamp, status, fee, discount, total after discount and fee, resource used (stock or minutes) | Jun Kang |
| order_items | order_id FK to orders.id and product_id FK to products.id form the PK. name, qty, cents per unit and minutes per unit preserve the original sale terms. | Jun Kang |
| requests | id PK, order_id FK to orders.id, reason, decision (pending, approved, declined) | Jun Kang records owner decisions |
| promotions | id PK, percent, active flag. Only one can be active. | Wilson |
| promo_products | promo_id FK to promotions.id and product_id FK to products.id form the PK. No rows for a promotion means all products. | Wilson |
| activity | id PK, created UTC time, action, reason | Wilson records AI activity without chat transcripts |
| notices | id PK, created UTC time, message, dismissed flag | Nafiz manages alerts from all features |

Nafiz coordinates shared changes and calls the team functions. Wilson reads receipts for sales. Keep receipts and line items for history. Mark refunds or dismiss notices instead of deleting records. Avoid deleting products or slots referenced by past orders.

## Opening examples

These are fictional demo values. Allergen notes in inventory.py are sample data only.

| Product | S$ | Ready | Minutes each |
|---|---:|---:|---:|
| Butter croissant | 4.50 | 12 | 10 |
| Sea salt cookie | 3.20 | 5 | 5 |
| Cinnamon roll | 5.50 | 3 | 10 |
| Brownie box | 12.00 | 2 | 20 |
| Banana loaf | 9.00 | 4 | 25 |
| Lemon tart | 6.50 | 6 | 15 |

Initial settings allow 14 days ahead, six units per basket, 20 orders per day and five per slot at noon and 4 pm. The two slots currently cap the day at ten orders. Tomorrow starts with 60 minutes on installation only. Add capacity for later dates before offering them. Delivery costs S$5. These are editable database values pending the owner forms.

## What code should I call?

Use a SQLite connection with db.row_factory = sqlite3.Row as in app.py. Before reading stock call setup(db) inside a fresh `with db:` block. Finish that block before checkout. It also resets ready stock to zero on first access each new Singapore day. Use restock.py from the README to refill the demo without erasing sales.

Jun Kang can test a mixed order with this Python example on a fresh demo connection. The screen must generate a new random token per checkout and reuse it on retries.

```python
from datetime import datetime
from secrets import token_urlsafe
from inventory import SG
from orders import checkout

token = token_urlsafe()
order_id = checkout(db, {"Brownie box": 1, "Sea salt cookie": 1},
                    token, "Demo guest", "00000000",
                    datetime.now(SG).date(), "12:00")
```

- No address means pickup. Pass address="Demo street" for delivery. The example costs S$15.20 for pickup or S$20.20 delivered. A 10% brownie-only discount makes delivery S$19.00. Discounts round down to cents and exclude fees.
- Payment simulation with success=False raises ValueError and saves nothing. Only checkout creates new paid orders. It checks the basket, limits and stock again. If any line fails, SQLite undoes the entire change. Show the guest an alternative and ask again. Never have chat call checkout without confirmation.
- Today uses finished stock. Future purchases reserve baking minutes. Three brownie boxes need 60 minutes. At 59 the entire order fails. Keep future reservations separate from walk-in stock when preparing the next day.
- Progress goes from confirmed to preparing, then ready for pickup or out for delivery, then completed. Only call approve_refund(db, request_id) after an owner approves a pending refund. It excludes the order from net sales. Only unstarted orders can restore same-day stock or still-future minutes. Later refunds require manual inventory review. No real money moves.
- summary(db) returns orders and sales in cents. Older starter orders migrate as completed demo sales with unknown paid_at. Their placeholder fulfilment date and noon slot do not consume limits. Exclude undated receipts from date-specific reports.

Before hosting, protect owner actions, validate tracking links, secure forms and enforce slot cutoffs. The sample noon button does not check the clock.
