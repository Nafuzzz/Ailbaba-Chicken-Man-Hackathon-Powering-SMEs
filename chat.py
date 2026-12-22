def reply(db, question):
    for item in db.execute("SELECT * FROM products"):
        if item['name'].split()[-1] in question.lower():
            return f"{item['name']} · S${item['cents']/100:.2f} each · {item['stock']} left"
    return "Try asking about a cookie, croissant or roll."
