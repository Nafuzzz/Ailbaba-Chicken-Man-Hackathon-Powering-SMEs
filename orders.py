"""Simulated checkout only. Pass a fresh token for each new basket."""
from datetime import datetime, timedelta
from secrets import token_urlsafe
from inventory import SG, setup


def checkout(db, basket, token, guest, phone, day, slot, address=None, success=True, today=None):
    """Return an order number. basket maps product names to quantities."""
    if not success:
        raise ValueError('Payment failed')
    if not token or not guest.strip() or not phone.strip():
        raise ValueError('Missing checkout details')
    today = today or datetime.now(SG).date()
    with db:
        setup(db, today)  # locks writes until the entire payment finishes
        previous = db.execute('SELECT id FROM orders WHERE token=?',(token,)).fetchone()
        if previous:
            return previous[0]
        rules = db.execute('SELECT * FROM settings').fetchone()
        if rules['paused'] or not today <= day <= today + timedelta(days=rules['horizon']):
            raise ValueError('Unavailable date')
        if not basket or any(type(q) is not int or q < 1 for q in basket.values()) or sum(basket.values()) > rules['item_limit']:
            raise ValueError('Choose a valid quantity')
        limit = db.execute('SELECT max_orders FROM slots WHERE label=?',(slot,)).fetchone()
        count, used = db.execute("""SELECT count(*),sum(slot=?) FROM orders
            WHERE day=? AND status!='refunded' AND paid_at IS NOT NULL""",(slot,str(day))).fetchone()
        if not limit or count >= rules['daily_limit'] or (used or 0) >= limit[0]:
            raise ValueError('Unavailable slot')
        promo = db.execute('SELECT id,percent FROM promotions WHERE active=1').fetchone()
        selected = {r[0] for r in db.execute('SELECT product_id FROM promo_products WHERE promo_id=?',(promo[0],))} if promo else set()
        lines = []
        subtotal = eligible = minutes = 0
        for name, qty in basket.items():
            p = db.execute('SELECT * FROM products WHERE name=?',(name,)).fetchone()
            if not p:
                raise ValueError('Unavailable product')
            if day == today and not db.execute('UPDATE products SET stock=stock-? WHERE id=? AND stock>=?',
                                               (qty,p['id'],qty)).rowcount:
                raise ValueError('Unavailable in that quantity')
            subtotal += qty*p['cents']
            if not selected or p['id'] in selected:
                eligible += qty*p['cents']
            minutes += qty*p['minutes']
            lines.append((p['id'],name,qty,p['cents'],p['minutes']))
        if day > today and not db.execute('UPDATE capacity SET minutes=minutes-? WHERE day=? AND minutes>=?',
                                          (minutes,str(day),minutes)).rowcount:
            raise ValueError('Unavailable baking time')
        fee = rules['fee'] if address is not None else 0
        if address is not None and not address.strip():
            raise ValueError('Enter a delivery address')
        discount = eligible*promo[1]//100 if promo else 0
        oid = db.execute("""INSERT INTO orders(token,tracking,guest,phone,method,address,day,slot,
            paid_at,fee,discount,total,resource) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (token,token_urlsafe(),guest,phone,'delivery' if address is not None else 'pickup',
             address,str(day),slot,datetime.now(SG).isoformat(),fee,discount,subtotal-discount+fee,
             'stock' if day == today else 'minutes')).lastrowid
        db.executemany('INSERT INTO order_items VALUES(?,?,?,?,?,?)',[(oid,*line) for line in lines])
        return oid


def approve_refund(db, request_id, today=None):
    """Owner only. Reclaim resources only for unstarted, unexpired orders."""
    today = today or datetime.now(SG).date()
    with db:
        setup(db,today)
        row = db.execute("""SELECT o.* FROM orders o JOIN requests r ON o.id=r.order_id
            WHERE r.id=? AND r.decision='pending' AND o.status!='refunded'""",(request_id,)).fetchone()
        if not row:
            raise ValueError('No eligible request')
        if row['status']=='confirmed' and row['day'] >= str(today):
            for pid, qty, minutes in db.execute('SELECT product_id,qty,minutes FROM order_items WHERE order_id=?',(row['id'],)):
                if row['resource']=='stock':
                    db.execute('UPDATE products SET stock=stock+? WHERE id=?',(qty,pid))
                elif row['day'] > str(today):
                    db.execute('UPDATE capacity SET minutes=minutes+? WHERE day=?',(qty*minutes,row['day']))
        db.execute("UPDATE orders SET status='refunded' WHERE id=?",(row['id'],))
        db.execute("UPDATE requests SET decision='approved' WHERE id=?",(request_id,))


def buy(db, name, qty, token):
    try:
        oid = checkout(db,{name:qty},token,'Demo guest','00000000',datetime.now(SG).date(),'12:00')
        return f'Demo order #{oid} confirmed for collection. No charge.'
    except ValueError as error:
        return str(error)
