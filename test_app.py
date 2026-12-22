import tempfile
import unittest
from app import app

class Demo(unittest.TestCase):
    def test_flow(self):
        with tempfile.TemporaryDirectory() as folder:
            app.config.update(TESTING=True, DATABASE=folder+'/test.db')
            client = app.test_client()
            def post(**data):
                return client.post('/', data=data, follow_redirects=True).get_data(as_text=True)
            self.assertIn('Fresh from', client.get('/').get_data(as_text=True))
            self.assertIn('S$11.00', post(product='Cinnamon roll', qty=2))
            self.assertIn('Unavailable', post(product='Cinnamon roll', qty=2))
            self.assertIn('Choose', post(product='Cinnamon roll', qty=-1))
            self.assertIn('1 left', post(question='rolls'))
