from collections import Counter
import unittest

from analysis import holding_changes, investigate
from server import ROOT, parse_investigation


class PortfolioFixturesTests(unittest.TestCase):
    def test_five_uploads_reconcile_and_have_two_down_years(self):
        files = sorted((ROOT / 'sample-dataset').glob('*.csv'))
        self.assertEqual(len(files), 5)
        data, _ = parse_investigation({'files': [file.read_text(encoding='utf-8') for file in files]})
        self.assertTrue(data['synthetic'])
        values = [entry['value'] for entry in investigate(data)['totals']]
        self.assertEqual(values, [184400, 270600, 231700, 365800, 319000])

        balances = Counter()
        for snapshot in data['snapshots']:
            for trade in data['transactions']:
                if trade['date'][:4] == snapshot['date'][:4]:
                    sign = 1 if trade['type'] == 'BUY' else -1
                    balances[trade['symbol']] += sign * int(trade['quantity'])
            self.assertEqual(+balances, {row['symbol']: row['quantity'] for row in snapshot['rows']})

        changes = holding_changes(*data['snapshots'][-2:])
        self.assertEqual(sum(row['change'] for row in changes), -46800)
        for row in changes:
            self.assertEqual(row['change'], row['price_effect'] + row['quantity_effect'])
        exit_row = next(row for row in changes if row['symbol'] == 'INFY')
        self.assertEqual((exit_row['price_effect'], exit_row['quantity_effect']), (0, -30000))
