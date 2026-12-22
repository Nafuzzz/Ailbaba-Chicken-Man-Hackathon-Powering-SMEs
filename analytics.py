def summary(db):
    return db.execute("SELECT count(*) AS orders, coalesce(sum(total),0) AS sales FROM orders").fetchone()
