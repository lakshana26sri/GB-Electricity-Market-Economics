import unittest
import pandas as pd
from grid_insight.data import demo_data
from historical_input_analysis import apply_price_inputs


class HistoricalInputTests(unittest.TestCase):
    def setUp(self):
        self.data = demo_data(days=1)
        self.day = self.data.settlement_date.iloc[0]
        self.gas = pd.DataFrame({'reported_date':[self.day], 'sap_pence_per_kwh':[3.0], 'sap_gbp_per_mwh':[30.0]})
        self.carbon = pd.DataFrame({'month':[self.day[:7]], 'uka_gbp_tco2':[45.0]})

    def test_uses_historical_price_and_cps(self):
        result=apply_price_inputs(self.data,self.gas,self.carbon)
        gas_rows=result[result.marginal_technology == 'Efficient CCGT']
        self.assertGreater(len(gas_rows),0)
        self.assertAlmostEqual(gas_rows.model_price_gbp_mwh.iloc[0],30/0.58 + 63*0.33 + 3)

    def test_missing_or_duplicate_input_fails(self):
        with self.assertRaisesRegex(ValueError,'missing'):
            apply_price_inputs(self.data,self.gas.iloc[0:0],self.carbon)
        with self.assertRaisesRegex(ValueError,'Duplicate'):
            apply_price_inputs(self.data,pd.concat([self.gas,self.gas]),self.carbon)

    def test_saved_gas_conversion(self):
        from pathlib import Path
        root=Path(__file__).resolve().parents[1]
        gas=pd.read_csv(root/'data/cache/ons_daily_gas_sap_2026.csv')
        self.assertEqual(len(gas),28)
        self.assertTrue(((gas.sap_pence_per_kwh * 10 - gas.sap_gbp_per_mwh).abs() < 1e-8).all())


if __name__ == '__main__': unittest.main()
