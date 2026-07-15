import unittest

import app as app_module


class RunEndpointTests(unittest.TestCase):
    def setUp(self):
        self.client = app_module.app.test_client()

    def test_base_case_run(self):
        code = """
import pandas as pd

def preprocess(df):
    df = df.copy()
    df['age'] = pd.to_numeric(df['age'], errors='coerce')
    df['age'] = df['age'].fillna(df['age'].median())
    return df
"""
        response = self.client.post('/api/run', json={
            'question_id': 1,
            'code': code,
            'run_mode': 'base_case'
        })
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data['total'], 1)
        self.assertTrue(data['results'][0]['passed'])

    def test_custom_cases_run(self):
        code = """
import pandas as pd

def preprocess(df):
    df = df.copy()
    df['age'] = pd.to_numeric(df['age'], errors='coerce')
    df['age'] = df['age'].fillna(df['age'].median())
    return df
"""
        response = self.client.post('/api/run', json={
            'question_id': 1,
            'code': code,
            'run_mode': 'tests',
            'custom_cases': [
                {'name': 'custom edge case', 'input_data': {'name': ['Zoe'], 'age': ['45']}}
            ]
        })
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertGreaterEqual(data['total'], 1)


if __name__ == '__main__':
    unittest.main()
