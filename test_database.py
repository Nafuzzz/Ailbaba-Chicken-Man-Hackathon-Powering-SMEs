import sqlite3
import unittest
from datetime import date, timedelta
from inventory import setup
from orders import checkout, approve_refund
from analytics import summary

TODAY = date(2027,1,5)
NEXT = TODAY + timedelta(days=1)


class Bakery(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(':memory:')
        self.addCleanup(self.db.close)
        self.db.row_factory = sqlite3.Row
        self.sql = self.db.execute
        with self.db:
            setup(self.db,TODAY)

    def pay(self, basket, token='one', day=TODAY, **options):
        return checkout(self.db,basket,token,'Demo','00000000',day,'12:00',today=TODAY,**options)

    def stock(self):
        return self.sql("SELECT stock FROM products WHERE name='Brownie box'").fetchone()[0]

    def refund(self):
        with self.db:
            self.sql("INSERT INTO requests(order_id,reason) VALUES(1,'test')")
        approve_refund(self.db,1,TODAY)

    def test_brownies(self):
        with self.assertRaises(ValueError):
            self.pay({'Brownie box':3})
        for _ in range(2):
            self.pay({'Brownie box':2})
        self.assertEqual(tuple(summary(self.db)),(1,2400))
        self.assertEqual(self.stock(),0)
        self.refund()
        with self.assertRaises(ValueError):
            approve_refund(self.db,1,TODAY)
        self.assertEqual(self.stock(),2)
        self.assertEqual(tuple(summary(self.db)),(0,0))

    def test_future(self):
        self.pay({'Brownie box':3},day=NEXT)
        self.assertEqual(self.stock(),2)
        self.assertEqual(self.sql('SELECT minutes FROM capacity').fetchone()[0],0)
        self.refund()
        self.assertEqual(self.sql('SELECT minutes FROM capacity').fetchone()[0],60)
        with self.db:
            self.sql('UPDATE capacity SET minutes=59')
        with self.assertRaises(ValueError):
            self.pay({'Brownie box':3},'two',NEXT)

    def test_rollback(self):
        with self.assertRaises(ValueError):
            self.pay({'Brownie box':1,'Cinnamon roll':4})
        with self.assertRaises(ValueError):
            self.pay({'Brownie box':1},success=False)
        self.assertEqual(self.stock(),2)
        self.assertEqual(tuple(summary(self.db)),(0,0))

    def test_promo(self):
        with self.db:
            self.sql('INSERT INTO promotions VALUES(1,10,1)')
            self.sql("INSERT INTO promo_products SELECT 1,id FROM products WHERE name='Brownie box'")
        self.pay({'Brownie box':1,'Sea salt cookie':1}, address='Demo street')
        self.assertEqual(tuple(summary(self.db)),(1,1900))
        self.assertEqual(self.sql('SELECT count(*) FROM order_items').fetchone()[0],2)

    def test_reset(self):
        with self.db:
            setup(self.db,NEXT)
        self.assertEqual(self.stock(),0)

    def test_limits(self):
        with self.db:
            self.sql('UPDATE slots SET max_orders=1')
        self.pay({'Brownie box':1})
        with self.assertRaises(ValueError):
            self.pay({'Brownie box':1},'two')
        self.assertEqual(self.stock(),1)

    def test_upgrade(self):
        db = sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.executescript("""CREATE TABLE products(name TEXT PRIMARY KEY,cents INTEGER,stock INTEGER);
            CREATE TABLE orders(id INTEGER PRIMARY KEY,product TEXT,qty INTEGER,total INTEGER);
            INSERT INTO products VALUES('Cinnamon roll',550,1);
            INSERT INTO orders VALUES(7,'Cinnamon roll',2,1100);""")
        with db:
            setup(db,TODAY)
        self.assertEqual(db.execute("SELECT stock FROM products WHERE name='Cinnamon roll'").fetchone()[0],1)
        self.assertEqual(tuple(summary(db)),(1,1100))
        self.assertEqual(db.execute('PRAGMA foreign_key_check').fetchall(),[])
