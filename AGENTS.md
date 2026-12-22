# Crumb & Co. | Instructions for coding assistants

Crumb is a Singapore home bakery demo. A guest asks for bakes, chooses an available option and confirms a simulated payment. The baker sees the sale and updated stock. Keep the project small enough for four first-time web developers to understand and demonstrate.

## Start each task

1. Identify the member and one outcome from the request. If ownership is unclear, ask who is working and what they want a customer or baker to be able to do.
2. Read [README.md](README.md) for setup and [ARCHITECTURE.md](ARCHITECTURE.md) for handoffs. Read [DATABASE.md](DATABASE.md) for data changes and [DESIGN.md](DESIGN.md) for screens. Inspect the actual code and tests. Planned pages in the guides may still be empty.
3. Check the current branch and working changes with `git status -sb`. Preserve unfinished work. Use an existing feature branch or help the member create one from up-to-date main before editing. Never discard changes to fix a conflict.
4. Explain the next small change in plain language. For a new concept, say what it does, why this feature needs it and give a bakery example. For example, a checkout token identifies one payment attempt so tapping Pay twice still creates one receipt. Keep explanations short.

## Who edits what

| Member | Main work | Python files | HTML folder |
|---|---|---|---|
| Nafiz | Chat, product cards, Qwen, login, navigation, notices | shop_pages.py, chat.py | templates/shop/ |
| Jun Kang | Checkout, tracking, orders, refunds, slots and limits | checkout_pages.py, orders.py | templates/checkout/ |
| Carlson | Products, ready stock, baking time and availability | products_pages.py, catalog.py | templates/products/ |
| Wilson | Dashboard, sales, promotions and activity | reports_pages.py, analytics.py, promotions.py | templates/reports/ |

Use the matching subfolder under static/ for feature assets. Add focused tests in test_*.py. Nafiz coordinates app.py, connection.py, inventory.py (database setup), templates/base.html, templates/ui.html, templates/home.html, templates/owner_preview.html and static/style.css.

Use the existing Flask Blueprint in your page file. A Blueprint groups related page addresses. All four are registered already. Keep calculations in the feature's logic file. Reuse the existing Flask app, SQLite database and Jinja templates. Extend base.html and import helpers from ui.html. Keep text labels on statuses and check phone layouts.

Read teammates' files to understand their functions. Before changing another member's files, shared layout, database structure or a function other people use, explain who is affected and coordinate with the relevant owner unless already agreed. Continue independent work using temporary test data. Avoid unrelated rewrites and new dependencies.

## Rules that keep the features compatible

- Use get_db() from connection.py in Flask pages. Keep dates in Singapore time, prices in integer cents and baskets as product names mapped to positive whole quantities. S$12 is 1200. Use money() for display.
- Chat can interpret requests. Python checks prices, stock, time, promotions and limits. Never invent availability or allergens. Ask for missing details. Use alternatives() for one product and orders.preview() for mixed baskets. A preview must never reserve stock.
- Use the session draft format in ARCHITECTURE.md. Preserve the basket across language changes. Keep phone numbers, addresses, secrets and chat transcripts out of the browser cookie.
- Only orders.checkout() finalises a sale. Recheck the quote before payment and ask again if it changed. Reuse the same token for repeated taps. Keep stock or minutes and the receipt in one transaction so all changes succeed or none do. Never commit inside catalog.reserve().
- Today's orders use ready stock. Future orders use baking minutes. A failed payment changes neither. Refunds need owner approval. Use analytics.summary() for overall sales and count receipts once, even with multiple items.
- Use fictional data and simulated PayNow only. Keep API keys and owner credentials on the server. Never commit .env files, database files, backups or real customer details. Never reset a teammate's database to make tests pass.
- The local owner preview is public and read-only. Before hosting, protect or remove it and the public sales footer. Enforce owner login on every owner page and action, protect forms against forged submissions and use private tracking keys for guests. A layout flag does not grant access.

## Check and explain the result

Run `python -m unittest` in the activated environment, or `.\.venv\Scripts\python.exe -m unittest` in Windows PowerShell. Use temporary databases. Add a test for the changed behaviour and a failure case where relevant. Check changed screens on phone and desktop. Report anything you could not run.

Use the relevant example on fresh test data.

| Member | What should happen |
|---|---|
| Nafiz | Asking for three brownie boxes offers two today or three tomorrow when slots allow. No order exists yet. |
| Jun Kang | Two Pay taps with one token create one receipt. A failed attempt leaves stock unchanged. |
| Carlson | Three boxes at 20 minutes fit 60 minutes and fail at 59. Tomorrow's order leaves today's stock alone. |
| Wilson | S$12 and S$18 paid plus a failed S$10 attempt show two sales and S$30. |

Finish with changed files, what works, how to try it, expected results and any remaining handoff. Explain unfamiliar Git steps before giving commands. Stage only relevant files. Push, open a pull request or merge only when the user asks. Include test results in the pull request.
