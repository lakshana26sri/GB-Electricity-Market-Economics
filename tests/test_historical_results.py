import unittest
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


class HistoricalResultsTest(unittest.TestCase):
    def test_cached_summary_matches_saved_periods(self):
        summary = pd.read_csv(ROOT/'outputs/period_comparison.csv')
        self.assertEqual(len(summary), 4)
        for row in summary.itertuples():
            data = pd.read_csv(ROOT/'outputs'/f'period_{row.start}_{row.end}.csv.gz')
            self.assertEqual(len(data), 336)
            self.assertEqual(data.observed_mid_gbp_mwh.notna().sum(), row.price_observations)
            self.assertAlmostEqual(data.wind_mw.mean(), row.mean_wind_mw, places=6)
            self.assertAlmostEqual(data.model_price_gbp_mwh.mean(), row.mean_cost_proxy_gbp_mwh, places=6)
            self.assertAlmostEqual(data.observed_mid_gbp_mwh.mean(), row.mean_observed_mid_gbp_mwh, places=6)


if __name__ == '__main__':
    unittest.main()
