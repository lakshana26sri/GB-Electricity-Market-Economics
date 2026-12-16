"""Reproduce scenario table from the included Elexon historical example."""
from pathlib import Path
import pandas as pd
from grid_insight.data import historical_data
from grid_insight.model import Scenario, compare_scenarios, run_scenario


def main():
    data = historical_data('2026-09-01', '2026-09-07')
    scenarios = [Scenario(), Scenario(name='Gas price +30%', gas_price_gbp_mwh_th=39),
                 Scenario(name='Carbon price +30%', carbon_price_gbp_t=58.5),
                 Scenario(name='Wind output -20%', wind_multiplier=0.8),
                 Scenario(name='Stress: demand proxy +30%', demand_multiplier=1.3)]
    result = compare_scenarios(data, scenarios)
    Path('outputs').mkdir(exist_ok=True)
    result.to_csv('outputs/scenario_comparison.csv', index=False)
    base = run_scenario(data, scenarios[0])
    print(result[['scenario','average_model_price_gbp_mwh','gas_generation_gwh','gas_emissions_ktco2']].round(2).to_string(index=False))
    print('Base gas marginal blocks:', base.marginal_technology.value_counts().to_dict())
    stress = run_scenario(data, scenarios[-1])
    print('Demand stress marginal blocks:', stress.marginal_technology.value_counts().to_dict())


if __name__ == '__main__':
    main()
