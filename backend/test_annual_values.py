import unittest
from annual_values import calculate_annual_values


class AnnualValuesTests(unittest.TestCase):
    def setUp(self):
        self.snapshots = [
            {'date': '2023-12-31', 'holdings': [{'symbol': 'A', 'quantity': 10, 'price': 100}]},
            {'date': '2024-12-30', 'holdings': [{'symbol': 'A', 'quantity': 10, 'price': 110}]},
        ]

    def test_totals_and_missing_flows(self):
        years = calculate_annual_values(self.snapshots)['years']
        self.assertEqual(years[1]['holdings_value'], 1100)
        self.assertEqual(years[1]['value_change_percent'], 10)
        self.assertIsNone(years[1]['xirr_percent'])

    def test_xirr_with_complete_flows(self):
        years = calculate_annual_values(self.snapshots, [], True)['years']
        self.assertAlmostEqual(years[1]['xirr_percent'], 10, places=3)

    def test_external_contribution_changes_xirr(self):
        years = calculate_annual_values(self.snapshots, [{'date': '2024-06-01', 'amount': -100}], True)['years']
        self.assertAlmostEqual(years[1]['xirr_percent'], 0, places=3)

    def test_ambiguous_flow_is_not_guessed(self):
        flows = [{'date': '2024-03-01', 'amount': 100}, {'date': '2024-06-01', 'amount': -100}]
        self.assertIsNone(calculate_annual_values(self.snapshots, flows, True)['years'][1]['xirr_percent'])


if __name__ == '__main__':
    unittest.main()
