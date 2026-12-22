"""SQLite setup. See DATABASE.md for a walkthrough."""
import secrets
from datetime import datetime, timedelta, timezone

SG = timezone(timedelta(hours=8))

# name, cents, opening stock, minutes, fictional allergen notes, description
MENU = [
    ('Butter croissant', 450, 12, 10, 'Wheat, milk, egg', 'Flaky butter pastry'),
    ('Sea salt cookie', 320, 5, 5, 'Wheat, milk, egg', 'Cookie with sea salt'),
    ('Cinnamon roll', 550, 3, 10, 'Wheat, milk, egg', 'Soft spiced roll'),
    ('Brownie box', 1200, 2, 20, 'Wheat, milk, egg', 'Box of fudge brownies'),
    ('Banana loaf', 900, 4, 25, 'Wheat, egg', 'Small banana loaf'),
    ('Lemon tart', 650, 6, 15, 'Wheat, milk, egg', 'Tart with lemon curd'),
]

SCHEMA = """
CREATE TABLE settings(
 id INTEGER PRIMARY KEY CHECK(id=1), paused INTEGER CHECK(paused IN (0,1)),
 fee INTEGER NOT NULL CHECK(fee>=0), horizon INTEGER NOT NULL CHECK(horizon>=0),
 item_limit INTEGER NOT NULL CHECK(item_limit>0), daily_limit INTEGER NOT NULL CHECK(daily_limit>0),
 stock_date TEXT NOT NULL);
CREATE TABLE products(
 id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL, cents INTEGER NOT NULL CHECK(cents>=0),
 stock INTEGER NOT NULL CHECK(stock>=0), minutes INTEGER NOT NULL CHECK(minutes>0),
 allergens TEXT, description TEXT, photo TEXT, low_at INTEGER NOT NULL DEFAULT 3 CHECK(low_at>=0));
CREATE TABLE capacity(day TEXT PRIMARY KEY NOT NULL, minutes INTEGER NOT NULL CHECK(minutes>=0));
CREATE TABLE slots(label TEXT PRIMARY KEY NOT NULL, max_orders INTEGER NOT NULL CHECK(max_orders>0));
CREATE TABLE promotions(id INTEGER PRIMARY KEY, percent INTEGER NOT NULL CHECK(percent BETWEEN 1 AND 100),
 active INTEGER NOT NULL DEFAULT 0 CHECK(active IN (0,1)));
CREATE UNIQUE INDEX one_active ON promotions(active) WHERE active=1;
CREATE TABLE promo_products(promo_id INTEGER REFERENCES promotions, product_id INTEGER REFERENCES products,
 PRIMARY KEY(promo_id,product_id)) WITHOUT ROWID;
CREATE TABLE orders(
 id INTEGER PRIMARY KEY, token TEXT UNIQUE NOT NULL, tracking TEXT UNIQUE NOT NULL,
 guest TEXT NOT NULL, phone TEXT NOT NULL, method TEXT NOT NULL CHECK(method IN ('pickup','delivery')),
 address TEXT, day TEXT NOT NULL, slot TEXT NOT NULL REFERENCES slots,
 paid_at TEXT, status TEXT NOT NULL DEFAULT 'confirmed' CHECK(status IN ('confirmed','preparing','ready','out','completed','refunded')),
 fee INTEGER NOT NULL DEFAULT 0 CHECK(fee>=0), discount INTEGER NOT NULL DEFAULT 0 CHECK(discount>=0),
 total INTEGER NOT NULL CHECK(total>=0), resource TEXT NOT NULL CHECK(resource IN ('stock','minutes')),
 CHECK(method='pickup' OR length(trim(coalesce(address,'')))>0));
CREATE TABLE order_items(
 order_id INTEGER REFERENCES orders, product_id INTEGER REFERENCES products,
 name TEXT NOT NULL, qty INTEGER NOT NULL CHECK(qty>0), cents INTEGER NOT NULL CHECK(cents>=0),
 minutes INTEGER NOT NULL CHECK(minutes>=0), PRIMARY KEY(order_id,product_id)) WITHOUT ROWID;
CREATE TABLE requests(id INTEGER PRIMARY KEY, order_id INTEGER NOT NULL REFERENCES orders,
 reason TEXT NOT NULL, decision TEXT NOT NULL DEFAULT 'pending' CHECK(decision IN ('pending','approved','declined')));
CREATE TABLE activity(id INTEGER PRIMARY KEY, created TEXT DEFAULT CURRENT_TIMESTAMP, action TEXT NOT NULL, reason TEXT);
CREATE TABLE notices(id INTEGER PRIMARY KEY, created TEXT DEFAULT CURRENT_TIMESTAMP, message TEXT NOT NULL,
 dismissed INTEGER DEFAULT 0 CHECK(dismissed IN (0,1)));
"""


def setup(db, today=None):
    """Call on a fresh connection before reading stock. Caller commits."""
    today = today or datetime.now(SG).date()
    db.execute('PRAGMA foreign_keys=ON')
    db.execute('BEGIN IMMEDIATE')
    version = db.execute('PRAGMA user_version').fetchone()[0]
    if version == 1:
        if db.execute('SELECT stock_date FROM settings').fetchone()[0] < str(today):
            db.execute('UPDATE products SET stock=0')
            db.execute('UPDATE settings SET stock_date=?', (str(today),))
        return
    if version:
        raise ValueError('Unknown database version')
    old = db.execute('PRAGMA table_info(products)').fetchall()
    if old:
        if [r[1] for r in old] != ['name','cents','stock']:
            raise ValueError('Unknown starter schema')
        db.execute('ALTER TABLE products RENAME TO old_products')
        db.execute('ALTER TABLE orders RENAME TO old_orders')
    for statement in SCHEMA.split(';'):
        if statement.strip():
            db.execute(statement)
    db.execute('INSERT INTO settings VALUES(1,0,500,14,6,20,?)', (str(today),))
    db.executemany('INSERT INTO slots VALUES(?,5)', [('12:00',), ('16:00',)])
    db.execute('INSERT INTO capacity VALUES(?,60)', (str(today+timedelta(days=1)),))
    db.executemany('INSERT INTO products(name,cents,stock,minutes,allergens,description) VALUES(?,?,?,?,?,?)', MENU)
    if old:
        for name, cents, stock in db.execute('SELECT * FROM old_products'):
            db.execute('''INSERT INTO products(name,cents,stock,minutes) VALUES(?,?,?,20)
                          ON CONFLICT(name) DO UPDATE SET cents=excluded.cents,stock=excluded.stock''',
                       (name,cents,stock))
        for oid, name, qty, total in db.execute('SELECT * FROM old_orders'):
            pid = db.execute('SELECT id FROM products WHERE name=?',(name,)).fetchone()[0]
            db.execute("""INSERT INTO orders(id,token,tracking,guest,phone,method,day,slot,total,resource,status)
                          VALUES(?,?,?,'Legacy demo','','pickup',?,'12:00',?,'stock','completed')""",
                       (oid,secrets.token_urlsafe(),secrets.token_urlsafe(),str(today),total))
            db.execute('INSERT INTO order_items VALUES(?,?,?,?,?,0)', (oid,pid,name,qty,total//qty))
        db.execute('DROP TABLE old_orders')
        db.execute('DROP TABLE old_products')
    db.execute('PRAGMA user_version=1')
