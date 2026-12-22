"""One local database connection per Flask request."""
import sqlite3
from flask import current_app, g
from inventory import setup


def get_db():
    if 'db' not in g:
        db = sqlite3.connect(current_app.config['DATABASE'])
        g.db = db
        db.row_factory = sqlite3.Row
        with db:
            setup(db)
    return g.db


def close_db(error=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()
