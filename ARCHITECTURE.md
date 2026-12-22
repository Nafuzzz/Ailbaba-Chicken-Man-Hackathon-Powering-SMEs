# Crumb & Co. | How the four features work together

Run **one** Flask website with the [README](README.md). On your laptop all four features use your copy of demo.db. A teammate's laptop has its own copy. GitHub combines code changes. To demonstrate a purchase appearing on the owner screen, use two windows connected to the same running app and refresh the owner view.

## Where to work

A route connects a web address to a Python function. A template is the HTML file it displays. A Flask Blueprint groups one person's routes in one file. All four groups are already connected in app.py. Add routes to your own file without touching app.py. Only the starter at / exists today. The remaining addresses are agreed working paths for development.

| Member | Route file and Python logic | Create HTML inside | Planned addresses |
|---|---|---|---|
| Nafiz | shop_pages.py, chat.py | templates/shop/ | / entry, /shop chat, /login, /owner/notices |
| Jun Kang | checkout_pages.py, orders.py | templates/checkout/ | /checkout, /track/&lt;tracking&gt;, /owner/orders, /owner/settings |
| Carlson | products_pages.py, catalog.py | templates/products/ | /owner/products, /owner/inventory |
| Wilson | reports_pages.py, analytics.py, promotions.py | templates/reports/ | /owner dashboard, /owner/analytics, /owner/promotions, /owner/activity |

Nafiz coordinates app.py, connection.py, inventory.py (database setup), templates/home.html, shared navigation, static/style.css and the future owner login. Discuss database changes with Carlson and the affected feature owner first. Use static/shop/, static/checkout/, static/products/ or static/reports/ for feature assets. No second Flask app, database or separate web server needed.

Example for Wilson to add in reports_pages.py after owner access is ready. The template goes in templates/reports/dashboard.html. Use the existing pages variable.

```python
from flask import render_template
from analytics import summary
from connection import get_db

@pages.get('/owner')
def dashboard():
    return render_template('reports/dashboard.html', stats=summary(get_db()))
```

The starter has no owner login yet. Develop locally with fictional data. Nafiz must protect /owner and every /owner/ address and action before hosting. Use a private tracking key for guests. Never expose the checkout token or rely on a sequential order number for access.

## One customer asks for three brownie boxes

```mermaid
sequenceDiagram
    participant N as Nafiz chat
    participant J as Jun Kang checkout
    participant C as Carlson inventory
    participant W as Wilson pricing and sales
    N->>J: Preview three today
    J->>C: Check ready stock
    C-->>J: Only two ready
    N->>J: Try two today and three tomorrow
    J->>C: Check each option
    J->>W: Apply current promotion
    J-->>N: Return valid slots and totals
    Note over N,J: Guest chooses and confirms payment
    N->>J: Pass chosen basket and date
    J->>J: Recheck availability and price
    J->>C: Reserve inside checkout
    J->>J: Save one paid receipt
    W->>W: Read committed sales on refresh
```

Two today cost S$24. Three tomorrow cost S$36 and need 60 minutes. With 59 minutes the second choice disappears. These are fresh demo values before promotions or delivery. Checking a choice reserves nothing.

## What to pass between files

A function is a named task. Pass it inputs and use the result it returns. Import Python functions directly. No HTTP calls between teammates' files are needed.

| Function already available | Inputs and result |
|---|---|
| connection.get_db() | In a Flask page, call once to get the shared database connection for that request. Flask closes it afterwards. |
| chat.alternatives(db, name, qty, day, delivery=False) | One product. Returns a list of valid choices with day, basket, slots and total. Empty means ask for a different request. |
| orders.preview(db, basket, day, delivery=False) | Returns slots, lines, minutes, subtotal, fee, discount and total. Catch ValueError when unavailable. No deductions. |
| catalog.check_items(db, basket, day, today) | Returns receipt lines and minutes. Each line contains product ID, name, quantity, cents per unit and minutes per unit in that order. |
| promotions.discount_cents(db, lines) | Returns an integer discount on products only. |
| orders.checkout(db, basket, token, guest, phone, day, slot, address=None, success=True) | Simulated payment. Returns order ID. Only checkout calls catalog.reserve. For delivery pass an address. See [database examples](DATABASE.md). |
| analytics.summary(db) | Returns a row. Use stats['orders'] and stats['sales'] in cents. Refunded orders are excluded. |

### Planned handoff from chat to checkout

1. Nafiz maps a guest's words to exact product names and whole quantities. Qwen interprets language. Python checks prices and availability. For a mixed basket call preview directly. Ask if the request is unclear.
2. After the guest chooses, save only the basket, ISO date, slot and delivery flag under Flask session['draft']. Example below. Keep phone, address, credentials and chat transcripts out of the browser cookie.
3. Jun Kang reads the draft at /checkout. Convert day with date.fromisoformat. Call preview again after edits. If the draft is missing, return to the shop. A quote is not a sale.
4. On review, generate a random checkout token once per checkout attempt. Reuse it for repeated Pay clicks. If prices or availability change, ask for confirmation again. Only call checkout after explicit simulated payment. Show an alternative if checkout raises ValueError. Clear the draft on success and look up the private tracking key using the returned ID.
5. Wilson reads sales from the saved orders. Never increment a separate sales counter. Prefix owner pages with /owner. All owner updates need authentication and form protection before deployment.

```python
session['draft'] = {
    'basket': {'Brownie box': 2},
    'day': day.isoformat(),
    'slot': '12:00',
    'delivery': False
}
```

Use Singapore dates, integer cents and exact product names. Whichever screen shows the price, call preview. Never accept a price from Qwen or a guest form. The current demo button uses a fixed noon slot and dummy guest. The review screen, live clock cutoffs, final price-change confirmation and private tracking page are still to build.

## First independent tasks

| Member | Start here | Check before requesting review |
|---|---|---|
| Nafiz | Connect the chat form to alternatives using a fixed sample request before adding Qwen. | Request three boxes. Show two choices with zero orders until payment. |
| Jun Kang | Build a review page using the example draft in a test session. | Repeat Pay with one token. Exactly one order appears. Failed payment changes nothing. |
| Carlson | Build the ready stock and tomorrow's minutes editor. | Change tomorrow from 60 to 59 minutes. The three-box choice disappears. |
| Wilson | Build the dashboard using summary. | Two paid orders of S$12 and S$18 plus a failed S$10 attempt show two sales and S$30. |

Run `python -m unittest` in the activated environment. For just the shared brownie and pricing examples run `python -m unittest test_handoffs -v`. Use a separate branch per feature. Include the test result and changed files in the pull request. Tell the team before changing any function's inputs or output.
