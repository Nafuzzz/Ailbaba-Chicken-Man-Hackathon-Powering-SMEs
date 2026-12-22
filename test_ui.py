import tempfile
import unittest
from unittest.mock import patch
from app import app


class Design(unittest.TestCase):
    def test_demo_views(self):
        with tempfile.TemporaryDirectory() as folder, patch.dict(
                app.config, TESTING=True, DATABASE=folder+'/demo.db'):
            client = app.test_client()
            self.assertIn('No orders yet', client.get('/owner-preview').text)
            self.assertIn('Only 2 left', client.get('/').text)
            result = client.post('/', data=dict(product='Brownie box', qty=2,
                                 token='sample'), follow_redirects=True)
            self.assertIn('Sold out', result.text)
            preview = client.get('/owner-preview').text
            self.assertIn('S$24.00', preview)
            self.assertIn('Order #1', preview)
            self.assertNotIn('00000000', preview)
            self.assertNotIn('Demo guest', preview)
