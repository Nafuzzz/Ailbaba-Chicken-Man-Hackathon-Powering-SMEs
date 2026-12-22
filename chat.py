def reply(db, question):
    for item in db.execute("SELECT * FROM products"):
        if any(word in question.lower() for word in item['name'].lower().split() if word != 'box'):
            return f"{item['name']} · S${item['cents']/100:.2f} each · {item['stock']} left"
    return "Try asking about a cookie, croissant or roll."
