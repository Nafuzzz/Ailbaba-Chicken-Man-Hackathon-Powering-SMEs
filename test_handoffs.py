import sqlite3
import unittest
from datetime import date
from analytics import summary
from chat import alternatives
from inventory import setup
from orders import checkout, preview


class Handoffs(unittest.TestCase):
    def setUp(self):
        self.day = date(2027, 1, 5)
        self.db = sqlite3.connect(':memory:')
        self.addCleanup(self.db.close)
        self.db.row_factory = sqlite3.Row
        with self.db:
            setup(self.db, self.day)

    def test_chat_to_receipt(self):
        choices = alternatives(self.db, 'Brownie box', 3, self.day, today=self.day)
        self.assertEqual([(c['day'], c['basket'], c['total']) for c in choices],
                         [('2027-01-05', {'Brownie box': 2}, 2400),
                          ('2027-01-06', {'Brownie box': 3}, 3600)])
        self.assertEqual(tuple(summary(self.db)), (0, 0))
        self.assertEqual(self.db.execute('SELECT minutes FROM capacity').fetchone()[0], 60)
        basket = choices[0]['basket']
        checkout(self.db, basket, 'guest1', 'Demo', '00000000', self.day, '12:00', today=self.day)
        with self.assertRaises(ValueError):
            checkout(self.db, basket, 'guest2', 'Demo', '00000000', self.day, '12:00', today=self.day)
        self.assertEqual(tuple(summary(self.db)), (1, 2400))

    def test_delivery_promo(self):
        with self.db:
            self.db.execute('INSERT INTO promotions VALUES(1,10,1)')
        basket = {'Brownie box': 1, 'Sea salt cookie': 1}
        quote = preview(self.db, basket, self.day, True, self.day)
        checkout(self.db, basket, 'demo', 'Demo', '00000000', self.day, '12:00',
                 address='Demo street', today=self.day)
        self.assertEqual(quote['total'], 1868)
        self.assertEqual(summary(self.db)['sales'], quote['total'])

    def test_slot_full(self):
        with self.db:
            self.db.execute('UPDATE slots SET max_orders=1')
        basket = {'Cinnamon roll': 1}
        checkout(self.db, basket, 'one', 'Demo', '00000000', self.day, '12:00', today=self.day)
        self.assertEqual(preview(self.db, basket, self.day, today=self.day)['slots'], ['16:00'])
        with self.assertRaises(ValueError):
            checkout(self.db, basket, 'two', 'Demo', '00000000', self.day, '12:00', today=self.day)

    def test_insufficient_minutes(self):
        with self.db:
            self.db.execute('UPDATE capacity SET minutes=59')
        options = alternatives(self.db, 'Brownie box', 3, self.day, today=self.day)
        self.assertEqual(len(options), 1)
        self.assertEqual(options[0]['basket'], {'Brownie box': 2})
