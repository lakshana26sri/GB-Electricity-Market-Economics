import unittest
from datetime import date
from dataclasses import replace
import numpy as np
import pandas as pd
from grid_insight.data import normalise_fuelhh, validate_coverage, ElexonError, demo_data
from grid_insight.model import Scenario, costed_stack, run_scenario

class QualityTests(unittest.TestCase):
    def test_partial_day_timestamp_uses_midnight(self):
        raw = pd.DataFrame([{'startTime':'2026-09-01T12:00:00Z', 'fuelType':'CCGT', 'generation':100}])
        self.assertEqual(normalise_fuelhh(raw).settlement_period.iloc[0], 27)

    def test_missing_period_rejected(self):
        raw = pd.DataFrame([{'settlement_date':'2026-09-01', 'settlement_period':1, 'fuel_type':'CCGT', 'generation_mw':100}])
        with self.assertRaises(ElexonError):
            validate_coverage(raw, date(2026, 9, 1), date(2026, 9, 1))

    def test_dst_day_coverage(self):
        raw = pd.DataFrame([{'settlement_date':'2026-10-25', 'settlement_period':i, 'fuel_type':'CCGT', 'generation_mw':100} for i in range(1, 51)])
        validate_coverage(raw, date(2026, 10, 25), date(2026, 10, 25))
        with self.assertRaises(ElexonError):
            validate_coverage(raw.iloc[:-1], date(2026, 10, 25), date(2026, 10, 25))

    def test_nonfinite_assumptions_rejected(self):
        with self.assertRaises(ValueError): costed_stack(replace(Scenario(), gas_price_gbp_mwh_th=np.nan))
        data = demo_data(days=1)
        data.loc[0, 'wind_mw'] = np.inf
        with self.assertRaises(ValueError): run_scenario(data, Scenario())

    def test_invalid_fleet_rejected(self):
        fleet = pd.DataFrame([dict(technology='A', capacity_mw=1, efficiency=0, vom_gbp_mwh=0, co2_t_mwh=0)])
        with self.assertRaises(ValueError): costed_stack(Scenario(), fleet)
