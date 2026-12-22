"""Local demo helper until the owner inventory screen exists."""
from contextlib import closing
import sqlite3
from app import app
from inventory import setup, MENU

if __name__ == '__main__':
    with closing(sqlite3.connect(app.config['DATABASE'])) as db, db:
        setup(db)
        db.executemany('UPDATE products SET stock=? WHERE name=?', [(p[2],p[0]) for p in MENU])
    print('Restored sample stock. Existing orders and sales kept.')
