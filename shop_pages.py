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
                           token=token_hex(), stats=summary(db), messages=get_flashed_messages())
