"""Jun Kang owns these routes. See ARCHITECTURE.md for paths."""
from flask import Blueprint, render_template

pages = Blueprint('checkout', __name__)


@pages.get('/checkout')
def review():
    return render_template('checkout/review.html')