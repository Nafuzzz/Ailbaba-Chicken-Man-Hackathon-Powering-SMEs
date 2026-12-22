"""Carlson's stock and baking rules. Database setup stays in inventory.py."""


def check_items(db, basket, day, today):
    """Read products without reserving stock. Return receipt lines and minutes."""
    lines = []
    minutes = 0
    for name, qty in basket.items():
        product = db.execute('SELECT * FROM products WHERE name=?', (name,)).fetchone()
        if not product:
            raise ValueError('Unavailable product')
        if day == today and qty > product['stock']:
            raise ValueError('Unavailable in that quantity')
        minutes += qty * product['minutes']
        lines.append((product['id'], name, qty, product['cents'], product['minutes']))
    if day > today:
        capacity = db.execute('SELECT minutes FROM capacity WHERE day=?', (str(day),)).fetchone()
        if not capacity or minutes > capacity[0]:
            raise ValueError('Unavailable baking time')
    return lines, minutes


def reserve(db, lines, minutes, day, today):
    """Only checkout calls this inside its payment transaction. Never commit here."""
    if day == today:
        for pid, name, qty, cents, per_item in lines:
            changed = db.execute('UPDATE products SET stock=stock-? WHERE id=? AND stock>=?',
                                 (qty, pid, qty))
            if not changed.rowcount:
                raise ValueError('Unavailable in that quantity')
    else:
        changed = db.execute('UPDATE capacity SET minutes=minutes-? WHERE day=? AND minutes>=?',
                             (minutes, str(day), minutes))
        if not changed.rowcount:
            raise ValueError('Unavailable baking time')
