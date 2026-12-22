import sqlite3
from contextlib import closing
from pathlib import Path
from flask import Flask, render_template, request, redirect, flash, get_flashed_messages
from secrets import token_hex
from inventory import setup
from orders import buy
from analytics import summary
from chat import reply

app = Flask(__name__)
app.secret_key = token_hex(32)
app.config['DATABASE'] = Path(__file__).with_name('demo.db')

@app.route('/', methods=['GET', 'POST'])
def home():
    with closing(sqlite3.connect(app.config['DATABASE'])) as db:
        db.row_factory = sqlite3.Row
        with db:
            setup(db)
        if request.method == 'POST':
            if 'question' in request.form:
                flash(reply(db, request.form['question']))
            else:
                flash(buy(db, request.form.get('product'), request.form.get('qty', type=int), request.form.get('token') or token_hex()))
            return redirect('/')
        return render_template('home.html', products=db.execute('SELECT * FROM products').fetchall(),
                               token=token_hex(), stats=summary(db), messages=get_flashed_messages())

if __name__ == '__main__':
    app.run()
