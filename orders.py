"""Simulated checkout only. Pass a fresh token for each new basket."""
from datetime import datetime, timedelta
from secrets import token_urlsafe
from inventory import SG, setup
from catalog import check_items, reserve
from promotions import discount_cents


def preview(db, basket, day, delivery=False, today=None):
    """Read-only quote for chat and checkout. Raises ValueError if unavailable."""
    today = today or datetime.now(SG).date()
    rules = db.execute('SELECT * FROM settings').fetchone()
    if rules['paused'] or not today <= day <= today + timedelta(days=rules['horizon']):
        raise ValueError('Unavailable date')
    if not basket or any(type(q) is not int or q < 1 for q in basket.values()) or sum(basket.values()) > rules['item_limit']:
        raise ValueError('Choose a valid quantity')
    counts = dict(db.execute("""SELECT slot,count(*) FROM orders
        WHERE day=? AND status!='refunded' AND paid_at IS NOT NULL GROUP BY slot""", (str(day),)))
    slots = [label for label, maximum in db.execute('SELECT label,max_orders FROM slots ORDER BY label')
             if counts.get(label, 0) < maximum]
    if not slots or sum(counts.values()) >= rules['daily_limit']:
        raise ValueError('Unavailable slot')
    lines, minutes = check_items(db, basket, day, today)
    subtotal = sum(qty * cents for pid, name, qty, cents, per_item in lines)
    discount = discount_cents(db, lines)
    fee = rules['fee'] if delivery else 0
    return dict(slots=slots, lines=lines, minutes=minutes, subtotal=subtotal,
                discount=discount, fee=fee, total=subtotal - discount + fee)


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
        quote = preview(db, basket, day, delivery=address is not None, today=today)
        if slot not in quote['slots']:
            raise ValueError('Unavailable slot')
        if address is not None and not address.strip():
            raise ValueError('Enter a delivery address')
        lines = quote['lines']
        reserve(db, lines, quote['minutes'], day, today)
        oid = db.execute("""INSERT INTO orders(token,tracking,guest,phone,method,address,day,slot,
            paid_at,fee,discount,total,resource) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (token,token_urlsafe(),guest,phone,'delivery' if address is not None else 'pickup',
             address,str(day),slot,datetime.now(SG).isoformat(),quote['fee'],quote['discount'],quote['total'],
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
