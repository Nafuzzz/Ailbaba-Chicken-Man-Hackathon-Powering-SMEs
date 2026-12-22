"""Nafiz owns the starter demo and future storefront."""
from secrets import token_hex
from flask import Blueprint, flash, get_flashed_messages, redirect, render_template, request
from connection import get_db
from orders import buy
from analytics import summary
from chat import reply

pages = Blueprint('shop', __name__)


@pages.route('/', methods=['GET', 'POST'])
def home():
    db = get_db()
    if request.method == 'POST':
        if 'question' in request.form:
            flash(reply(db, request.form['question']))
        else:
            flash(buy(db, request.form.get('product'), request.form.get('qty', type=int),
                      request.form.get('token') or token_hex()))
        return redirect('/')
    return render_template('home.html', products=db.execute('SELECT * FROM products').fetchall(),
                           limit=db.execute('SELECT item_limit FROM settings').fetchone()[0],
                           token=token_hex(), stats=summary(db), messages=get_flashed_messages())


@pages.get('/owner-preview')
def owner_preview():
    """Local design example. Never return guest details or tracking keys."""
    db = get_db()
    products = db.execute('SELECT * FROM products').fetchall()
    recent = db.execute('SELECT id, status, total FROM orders ORDER BY id DESC LIMIT 5').fetchall()
    return render_template('owner_preview.html', owner=True, products=products,
                           low_count=sum(p['stock'] <= p['low_at'] for p in products),
                           stats=summary(db), recent=recent)
