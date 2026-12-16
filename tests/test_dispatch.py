import math
import unittest

from merit_order import TECHNOLOGIES, dispatch, simulate


class DispatchTests(unittest.TestCase):
    def test_gas_and_coal_marginal_cost_and_capacity(self):
        gas = dispatch(10000, 0, 0)
        self.assertAlmostEqual(gas['cost_proxy_eur_mwh'], 83)
        coal = dispatch(30500, 0, 0)
        self.assertAlmostEqual(coal['Coal'], 750)
        self.assertAlmostEqual(coal['cost_proxy_eur_mwh'], 162)
        short = dispatch(40000, 0, 0)
        self.assertEqual(short['Coal'], 1000)
        self.assertAlmostEqual(short['unserved_mw'], 9250)
        self.assertTrue(math.isnan(short['cost_proxy_eur_mwh']))

    def test_carbon_changes_order(self):
        tech = TECHNOLOGIES.copy()
        tech.loc[tech.technology == 'Coal', 'variable_cost'] = 20
        self.assertGreater(dispatch(5000, 0, 0, 0, tech)['Coal'], 0)
        self.assertGreater(dispatch(5000, 0, 0, 100, tech)['Gas'], 0)

    def test_low_demand_and_balance(self):
        for demand in [0, 1000, 10000, 40000, 100000]:
            row = dispatch(demand, 1, 1)
            self.assertTrue(all(row[x] >= 0 for x in ['Wind', 'Solar', 'Nuclear', 'Gas', 'Coal']))
            self.assertAlmostEqual(sum(row[x] for x in ['Wind', 'Solar', 'Nuclear', 'Gas', 'Coal']) + row['unserved_mw'], demand)
        self.assertTrue((simulate().unserved_mw >= 0).all())


if __name__ == '__main__':
    unittest.main()
