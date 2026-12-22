# Ailbaba-Chicken-Man-Hackathon-Powering-SMEs

## Crumb & Co.

Local hackathon starter. Use sample data only. The stock helper matches keywords. Orders simulate collection with no payment. Everyone sees the owner preview. Add authentication, access controls and CSRF protection before hosting.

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

### Optional reset

Each laptop has its own database. To reset your local orders, sales and stock, stop the app with Ctrl+C. In the same PowerShell window, run `Rename-Item demo.db demo-backup.db`. If that backup already exists, use another name such as `demo-backup-2.db`. Restart the app and open the homepage. The app creates a fresh `demo.db` and keeps your old data in the backup.

## First tasks

| Owner | File | First milestone |
|---|---|---|
| Nafiz | chat.py, app.py, shared layout | Connect Qwen to interpret a request, show a draft and require confirmation. Keep keys on the server. |
| Jun Kang | orders.py | Add a checkout review and simulated PayNow. Deduct stock once on confirmation. |
| Carlson | inventory.py | Add restocking and daily baking capacity. Show low stock at three or fewer. |
| Wilson | analytics.py | Show units sold per product and a restock suggestion based on sales. |

Keep prices in integer cents. Agree on database changes together. Create separate templates for each feature and ask Nafiz to include them in home.html. Give Qoder one task at a time and review its changes.

## Collaborate

The owner invites each teammate as a collaborator. Accept before pushing. In your clone run these commands before editing. Replace inventory with your feature name.

```
git switch main
git pull --ff-only
git switch -c feature/inventory
```

After editing, run the tests again. Replace inventory.py with the files you changed.

```
git status
git add inventory.py
git commit -m "Add stock warnings"
git push -u origin feature/inventory
```

On GitHub open a pull request into main. Include what changed and how to test it. Ask another teammate to review before merging. Never commit real orders, secrets or database files.
