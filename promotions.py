"""Wilson's promotion rule. Delivery is never discounted."""


def discount_cents(db, lines):
    promo = db.execute('SELECT id,percent FROM promotions WHERE active=1').fetchone()
    if not promo:
        return 0
    selected = {row[0] for row in db.execute(
        'SELECT product_id FROM promo_products WHERE promo_id=?', (promo[0],))}
    eligible = sum(qty * cents for pid, name, qty, cents, minutes in lines
                   if not selected or pid in selected)
    return eligible * promo[1] // 100
