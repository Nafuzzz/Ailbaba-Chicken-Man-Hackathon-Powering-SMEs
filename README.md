# Ailbaba-Chicken-Man-Hackathon-Powering-SMEs

## Crumb & Co.

Local hackathon starter. Use sample data only. The stock helper matches keywords. The demo button simulates a paid pickup without moving money. Everyone sees the owner preview. Add authentication, access controls and CSRF protection before hosting.

**First time here?** Pick your [first feature and AI prompt](START_HERE.md) · [Nafiz](START_HERE.md#nafiz) · [Jun Kang](START_HERE.md#jun-kang) · [Carlson](START_HERE.md#carlson) · [Wilson](START_HERE.md#wilson)

## Run on Windows

Install Git for Windows, Python 3.12 with the py launcher and VS Code. Restart VS Code and run these lines in PowerShell. Skip the first two lines if already inside a clone.

```powershell
git clone https://github.com/Nafuzzz/Ailbaba-Chicken-Man-Hackathon-Powering-SMEs.git crumb
cd crumb
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest
.\.venv\Scripts\python.exe app.py
```

Open http://127.0.0.1:5000 and order two cinnamon rolls. On a fresh database you should see one left and S$11 in sales. Ask “Any rolls left?” to check. Stop with Ctrl+C. Run just the last command to restart.

### How the website remembers orders and stock

**You don’t need to create a database yourself.** The first time you open the homepage, the app uses SQLite to create a file called `demo.db` beside `app.py`. SQLite is the tool Python uses to save and read data in that file.

Think of the database like a workbook. Each table is a sheet. For example, products lists stock, orders stores receipts and order_items lists the products on each receipt. Read [the team database guide](DATABASE.md) for examples, responsibilities and the diagram.

**New day in Singapore?** Ready stock resets to zero the first time the app opens that day. Existing orders stay. To refill sample stock while keeping sales, stop the app, run `.\.venv\Scripts\python.exe restock.py` and restart. When upgrading an old starter, back up demo.db with the app stopped first. The app converts the original tables on first use.

| What you do on your laptop | Cinnamon rolls left | Sales |
|---|---:|---:|
| Open the homepage for the first time | 3 | S$0 |
| Buy two rolls at S$5.50 each | 1 | S$11 |
| Stop the app, restart it and open the homepage | 1 | S$11 |
| Reset the database and open the homepage | 3 | S$0 |

Each laptop has its own `demo.db`. If Carlson buys two rolls on his laptop, yours still shows three if you started fresh. GitHub shares the code. Your test orders stay on your laptop.

### Optional reset

**Skip this unless you want to start over with the original stock and no orders.** For example, you might want all three rolls back before repeating the demo.

1. Stop the app with Ctrl+C.
2. In the same PowerShell window, run `Rename-Item demo.db demo-backup.db`. If that backup name already exists, use `demo-backup-2.db` or another unused name.
3. Run `.\.venv\Scripts\python.exe app.py` and open http://127.0.0.1:5000 again.

Why rename it? The app looks for the exact name `demo.db`. Once you rename the file, the app can’t find it and creates a fresh one when you open the homepage. Your old orders and stock remain in the backup.

## Working with an AI assistant

Open the whole project folder. [AGENTS.md](AGENTS.md) explains who owns each file and how the features connect. Some assistants need you to point them to it. Start a new chat with this prompt, replacing the two bracketed parts.

> Read AGENTS.md in the project folder. I’m [name] and I want to [one task]. Explain how it works with a bakery example, check which files I own and help me make and test one small change. If you cannot read the file, tell me.

For example, Carlson could ask to show a low-stock warning when only three brownie boxes remain.

## First tasks

Start with [the shared design guide](DESIGN.md). It shows the customer and owner previews and how to reuse the layout, buttons, prices and stock labels.

Read [the team guide](ARCHITECTURE.md) for the page map, shared Python functions, sample checkout draft and each person's first test.

| Owner | Route file | Feature logic |
|---|---|---|
| Nafiz | shop_pages.py | chat.py and shared app |
| Jun Kang | checkout_pages.py | orders.py |
| Carlson | products_pages.py | catalog.py |
| Wilson | reports_pages.py | analytics.py and promotions.py |

Each route file is already registered. Build your own templates in the folder named in the guide. Coordinate schema changes in inventory.py with Nafiz.

## Collaborate

The owner invites each teammate as a collaborator. Accept before pushing. In your clone run these commands before editing. Replace inventory with your feature name.

```
git switch main
git pull --ff-only
git switch -c feature/inventory
```

After editing, run the tests again. Replace catalog.py with the files you changed.

```
git status
git add catalog.py
git commit -m "Add stock warnings"
git push -u origin feature/inventory
```

On GitHub open a pull request into main. Include what changed and how to test it. Ask another teammate to review before merging. Never commit real orders, secrets or database files.
