from pathlib import Path
from secrets import token_hex
from flask import Flask
from connection import close_db
from shop_pages import pages as shop
from checkout_pages import pages as checkout
from products_pages import pages as products
from reports_pages import pages as reports

app = Flask(__name__)
app.secret_key = token_hex(32)
app.config['DATABASE'] = Path(__file__).with_name('demo.db')
app.teardown_appcontext(close_db)
for pages in (shop, checkout, products, reports):
    app.register_blueprint(pages)

if __name__ == '__main__':
    app.run()
