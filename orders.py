def buy(db, name, qty):
    if not qty or not 1 <= qty <= 6:
        return "Choose 1 to 6 pieces."
    with db:
        changed = db.execute("UPDATE products SET stock=stock-? WHERE name=? AND stock>=?", (qty, name, qty))
        if not changed.rowcount:
            return "Unavailable in that quantity. Check the remaining stock."
        order = db.execute("INSERT INTO orders(product,qty,total) SELECT name,?,cents*? FROM products WHERE name=?", (qty, qty, name))
        return f"Demo order #{order.lastrowid} confirmed for collection. No charge."
