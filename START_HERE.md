# Crumb & Co. | Your first feature

Pick your name. Copy **only your prompt** into your coding assistant with the whole project folder open. The prompt starts one small task. The later milestones show where it leads.

[Nafiz](#nafiz) · [Jun Kang](#jun-kang) · [Carlson](#carlson) · [Wilson](#wilson)

## Before editing

1. Accept the GitHub invitation. Follow [Run on Windows](README.md#run-on-windows) if this is your first setup. If you already have the folder, open it instead of cloning again.
2. Run `git status -sb` in the project terminal. A branch is your own line of work. If you have unfinished changes, keep them and ask your assistant to explain the output before switching. With a clean folder, follow [Collaborate](README.md#collaborate) using the branch name below. If that branch already exists, switch to it instead of creating it again.
3. Run `.\.venv\Scripts\python.exe -m unittest` in PowerShell before editing. The starter has 13 tests. If more have been added, run those too. Start the app with `.\.venv\Scripts\python.exe app.py`. Open http://127.0.0.1:5000 and check that the menu loads. Stop with Ctrl+C. The new page addresses below are targets you will build.
4. Use fictional details. Ask the assistant to show which files it read. If it cannot see the project, provide [AGENTS.md](AGENTS.md) and the relevant files. Never paste credentials, .env or demo.db into a chat.

A **temporary test database** is a disposable copy created just for a test. Examples below assume fresh sample stock, no promotion and open slots. Use test_database.py and test_handoffs.py as examples. Keep your actual demo.db intact. Each laptop has its own data.

## Nafiz

**First result** A customer asks for three brownie boxes and sees two possible orders before paying.

Branch `feature/shop-options` · Page `/shop` · Files `shop_pages.py`, `chat.py`, `templates/shop/`, `test_shop_options.py`

### Copy into your AI

> I’m Nafiz. Read AGENTS.md and my section in START_HERE.md. Check my branch and explain one step at a time using the brownie example. Build only my first result. Add /shop to the existing shop Blueprint. Keep the starter at / working. Start with a clearly labelled sample request for three Brownie boxes today. Call chat.alternatives using the exact product name "Brownie box" and Singapore’s date. Render the returned quantities, dates, slots and totals using the shared design. Let the guest choose an option and slot. Revalidate the selection with orders.preview and store the draft in the format in ARCHITECTURE.md. Show a summary on /shop until /checkout exists. Don’t place an order, hard-code returned options or call Qwen yet. Add temporary database tests, run the suite and show me how to check the page. Explain the changed files. Leave pushing to me.

### Check your work

- Fresh data should offer two today for S$24 or three tomorrow for S$36. Select two today at noon. Check that stock is still two and sales are still zero.
- Change tomorrow to 59 minutes in a test. The three-box option should disappear. If no options remain, ask for another choice.
- Share the draft example below with Jun Kang. Once his route is merged, replace the temporary summary with a handoff to /checkout.

**Next milestones** Protect owner routes with one shared login and form protection before enabling owner edits. Coordinate this with Carlson and Wilson. Then connect Qwen to interpret natural language and ask about unclear quantities. Keep pricing in Python. Test language switching without losing the basket.

## Jun Kang

**First result** A guest can review a basket and see the correct amount before paying.

Branch `feature/checkout-review` · Page `/checkout` · Files `checkout_pages.py`, `orders.py`, `templates/checkout/`, `test_checkout_review.py`

### Copy into your AI

> I’m Jun Kang. Read AGENTS.md and my section in START_HERE.md. Check my branch and explain how a Flask session carries a basket between pages. Build only the review step at /checkout using the existing checkout Blueprint. Read session['draft'] from the shared example below. Convert its date with date.fromisoformat. Use orders.preview for available slots, subtotal, discount, delivery fee and total. Show the chosen items and slot in a shared template. For a missing or invalid draft, show a clear way back to the starter at /. If the selected slot is full, ask the guest to choose again. Don’t submit payment yet. Use the Flask test client’s session_transaction to supply the draft in tests so I can work without Nafiz’s screen. Never add a public test route. Run the suite and explain how I can verify the result. Leave pushing to me.

### Check your work

- With a test draft for two boxes, pickup should cost S$24 and delivery S$29. Refreshing the review must leave two boxes and zero sales.
- Opening /checkout directly without a basket should show a helpful message. To see a populated review before chat exists, have your assistant save the test response locally for inspection.
- Send Nafiz the expected draft fields and the result for a missing or full slot.

**Next milestones** Add fictional guest details and simulated PayNow. Recheck the price and slot before payment. Call orders.checkout with the same token for repeated taps. Confirm one receipt for two taps and zero deductions for failed payment. Then add private tracking, owner order status, slot settings and owner-reviewed refunds.

## Carlson

**First result** A baker can see ready stock for today and baking time for tomorrow separately.

Branch `feature/inventory-view` · Page `/owner/inventory` · Files `products_pages.py`, `catalog.py`, `templates/products/`, `test_inventory_view.py`

### Copy into your AI

> I’m Carlson. Read AGENTS.md and my section in START_HERE.md. Check my branch. Explain the difference between ready stock and future baking time with brownies. Build only a read-only inventory view on the existing products Blueprint at /owner/inventory. Use get_db(), Singapore dates and the shared stock badge. Show each product’s name, stock, low-stock threshold and minutes per unit. Display tomorrow’s remaining minutes separately. A missing capacity row means closed. Reuse the existing availability checks. Keep inventory.py and the database schema unchanged. Respect any existing owner login. Until login exists, keep this strictly local with fictional data. Add temporary database tests for 60 and 59 minutes. Run the suite, explain the changes and show me how to check the page. Leave pushing to me.

### Check your work

- A fresh database shows two brownie boxes ready, 20 minutes per box and 60 minutes tomorrow. Three tomorrow fit exactly. At 59 minutes they no longer fit.
- Reserve three tomorrow through checkout in a test. Tomorrow should have zero minutes remaining. Today's stock should still be two.
- Tell Nafiz and Jun Kang which conditions cause a product or date to be unavailable.

**Next milestones** Once owner access is protected, add restocking and capacity editing. Then build product editing, allergen notes, photos and low-stock notices. Verify edits change what customers can order.

## Wilson

**First result** A baker can see the correct paid order count and sales total, even when one payment fails.

Branch `feature/sales-dashboard` · Page `/owner` · Files `reports_pages.py`, `analytics.py`, `templates/reports/`, `test_sales_dashboard.py`

### Copy into your AI

> I’m Wilson. Read AGENTS.md and my section in START_HERE.md. Check my branch. Explain why one receipt with two products counts as one sale. Build only a read-only dashboard at /owner on the reports Blueprint. Use analytics.summary and the shared money and metric helpers. Show all-time net sales, paid order count and a helpful empty state. Keep Nafiz’s /owner-preview unchanged. Respect any existing owner login. Until login exists, use only local fictional data. Test using the three attempts below through orders.checkout in a temporary database. Handle the expected failed payment in the test. Don’t hard-code the sales figures or seed my demo.db. Run the suite, explain the changes and show me how to check the page. Leave pushing to me.

### Check your work

Use pickup today, distinct checkout tokens and no active promotion. All three baskets use the existing catalogue.

| Attempt | Basket | Expected result |
|---|---|---|
| 1 | One brownie box | S$12 paid |
| 2 | Two banana loaves | S$18 paid |
| 3 | One croissant and one cinnamon roll | S$10 failed with success=False |

- Expect **two paid orders and S$30**. With no orders, show zero. Add a separate successful mixed basket test to check that two lines count as one receipt.
- Verify a refunded order drops out of the totals. Share the figures with Jun Kang so both screens agree.

**Next milestones** Add units sold and product rankings, then date-based sales reports. Keep undated legacy orders out of date-specific reports. Add AI activity and Qwen summaries based on calculated figures. Later, let the owner activate one promotion at a time.

## Shared example

A draft is a temporary basket. It does not reserve a slot or create an order. Use this in a test with a fresh database and the same date for setup and preview.

```python
from datetime import datetime
from inventory import SG

draft = {
    "basket": {"Brownie box": 2},
    "day": datetime.now(SG).date().isoformat(),
    "slot": "12:00",
    "delivery": False
}
```

## Finish one task at a time

1. Run the full test command again. Check the page on a narrow phone and desktop. Explain one success and one failure in your own words.
2. Review `git status` and `git diff`. Look at new files too. Follow the README to stage only your files, commit and push your branch. A pull request lets the team review the change before combining it with main.
3. In the pull request include **what changed**, **how to try it**, **expected result**, **tests run** and **what another member needs to know**. Ask Nafiz or a teammate to review. Keep shared changes in coordination with their owner.

## Team checkpoints

Use the dates from the team plan. These are group goals, separate from each person's first task.

| Target | Show the team |
|---|---|
| 3 Jan 2027 | One sample purchase appears after refreshing the owner view. Test Qwen access and hosting readiness early. Keep unprotected demo pages offline. |
| 10 Jan | Connect chat, inventory and checkout. Run the brownie journey below. |
| 17 Jan | Run the protected online journey with Qwen. Test failed payments and double taps. |
| 24 Jan | Freeze features. Test phones, draw the system diagram and prepare submission materials. |
| 28 Jan | Rehearse and verify the submission. Reserve 29–31 Jan for fixes. |

**Brownie journey** Use one running app and two browser windows sharing the same database. Start with clean temporary test data. Ask for three boxes today. Choose two today for pickup. Pay once. Carlson should see zero ready stock, Jun Kang one receipt, Wilson S$24 and Nafiz no further same-day brownies. Refresh both windows to confirm the result persists. On a separate fresh run choose three tomorrow. Expect S$36, zero minutes tomorrow and two boxes still available today.
