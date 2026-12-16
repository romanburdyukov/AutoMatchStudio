import os
import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path
from app import app
from orchestrator import run


class AutoTests(unittest.TestCase):
    def setUp(self):
        env = patch.dict(os.environ, OPENROUTER_API_KEY='')
        env.start()
        self.addCleanup(env.stop)
        self.client = app.test_client()

    def select(self, text='экономичная машина для города', ids=(0, 4, 7)):
        return self.client.post('/recommend', json={'query': text, 'ids': ids})

    def test_catalog(self):
        self.assertEqual(len(self.client.get('/cars').json['cars']), 9)

    def test_city(self):
        self.assertEqual(self.select().json['ids'][0], 0)

    def test_drive(self):
        self.assertEqual(self.select('полный привод', [0, 5]).json['ids'][0], 5)

    def test_empty(self):
        self.assertEqual(self.select(ids=[]).status_code, 400)

    def test_fallback(self):
        with patch.dict(os.environ, OPENROUTER_API_KEY='mock'), patch('app.ask', side_effect=TimeoutError):
            self.assertEqual(self.select().json['ids'][0], 0)

    def test_filter(self):
        with patch.dict(os.environ, OPENROUTER_API_KEY='mock'), patch('app.ask', return_value=('mock', '[3,4,4]')):
            self.assertEqual(self.select().json['ids'], [4])

    def test_input(self):
        self.assertEqual(self.select(' ').status_code, 400)

    def test_pipeline(self):
        def fake(key, role, task):
            if role == 'lead':
                for name in ['developer', 'ux', 'tester']:
                    self.assertIn('result-' + name, task)
            return 'mock', 'result-' + role
        with TemporaryDirectory() as folder:
            self.assertTrue(run('', Path(folder), fake))
