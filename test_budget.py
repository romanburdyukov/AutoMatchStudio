import unittest
from app import app


class BudgetTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def calc(self, **kwargs):
        return self.client.post('/plan', json=dict({'limit': 2000000, 'km': 15000, 'price': 62}, **kwargs))

    def test_pages(self):
        for route in ['/', '/catalog', '/static/cars.png', '/static/studio.js']:
            with self.client.get(route) as result:
                self.assertEqual(result.status_code, 200)

    def test_honda(self):
        car = next(c for c in self.calc().json if c['id'] == 0)
        self.assertEqual((car['annual'], car['total'], car['balance']), (45570, 1495570, 504430))

    def test_zero(self):
        self.assertTrue(all(c['annual'] == 0 for c in self.calc(km=0).json))

    def test_invalid(self):
        for value in [-1, True, 300001, 'word']:
            self.assertEqual(self.calc(km=value).status_code, 400)

    def test_order(self):
        amounts = [c['total'] for c in self.calc().json]
        self.assertEqual(sorted(amounts), amounts)
