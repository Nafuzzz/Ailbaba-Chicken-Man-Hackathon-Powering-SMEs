def setup(db):
    db.execute("CREATE TABLE IF NOT EXISTS products(name TEXT PRIMARY KEY, cents INTEGER, stock INTEGER CHECK(stock>=0))")
    db.executemany("INSERT OR IGNORE INTO products VALUES(?,?,?)", [
        ("Butter croissant", 450, 12), ("Sea salt cookie", 320, 5),
        ("Cinnamon roll", 550, 3)])
    db.execute("CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY, product TEXT, qty INTEGER, total INTEGER)")
