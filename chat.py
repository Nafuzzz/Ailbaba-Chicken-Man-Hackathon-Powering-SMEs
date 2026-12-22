def reply(db, question):
    for item in db.execute("SELECT * FROM products"):
        if any(word in question.lower() for word in item['name'].lower().split() if word != 'box'):
            return f"{item['name']} · S${item['cents']/100:.2f} each · {item['stock']} left"
    return "Try asking about a cookie, croissant or roll."


def alternatives(db, name, qty, day, delivery=False, today=None):
    """For one product, try fewer on the requested day and the full amount next day."""
    from datetime import datetime, timedelta
    from inventory import SG
    from orders import preview

    today = today or datetime.now(SG).date()
    limit = db.execute('SELECT item_limit FROM settings').fetchone()[0]
    if type(qty) is not int or not 1 <= qty <= limit or day < today:
        return []
    choices = []
    for candidate in (day, day + timedelta(days=1)):
        amounts = range(qty, 0, -1) if candidate == day else [qty]
        for amount in amounts:
            try:
                quote = preview(db, {name: amount}, candidate, delivery, today)
            except ValueError:
                continue
            choices.append(dict(day=candidate.isoformat(), basket={name: amount},
                                slots=quote['slots'], total=quote['total']))
            if candidate == day and amount == qty:
                return choices
            break
    return choices
