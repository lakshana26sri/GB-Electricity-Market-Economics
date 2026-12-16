"""Transparent half-hourly merit-order dispatch and scenario economics.

This is an *illustrative* gas-stack model, not a unit commitment or a wholesale
price forecasting engine. Supply/demand quantities are in MW; prices in GBP/MWh.
"""
from dataclasses import dataclass, asdict
from typing import Optional
import numpy as np
import pandas as pd

INTERVAL_HOURS = 0.5

GAS_FLEET = pd.DataFrame([
    dict(technology='Efficient CCGT', capacity_mw=15000., efficiency=0.58, vom_gbp_mwh=3., co2_t_mwh=0.33),
    dict(technology='Average CCGT', capacity_mw=15000., efficiency=0.52, vom_gbp_mwh=4., co2_t_mwh=0.37),
    dict(technology='Older CCGT', capacity_mw=10000., efficiency=0.46, vom_gbp_mwh=5., co2_t_mwh=0.42),
    dict(technology='OCGT peaker', capacity_mw=5000., efficiency=0.35, vom_gbp_mwh=8., co2_t_mwh=0.55),
])

@dataclass(frozen=True)
class Scenario:
    name: str = 'Base case'
    gas_price_gbp_mwh_th: float = 30.0
    carbon_price_gbp_t: float = 45.0
    demand_multiplier: float = 1.0
    wind_multiplier: float = 1.0
    solar_multiplier: float = 1.0
    nuclear_multiplier: float = 1.0
    imports_multiplier: float = 1.0
    scarcity_price_gbp_mwh: float = 3000.0
    gas_capacity_multiplier: float = 1.0

    def validate(self):
        if any(not np.isfinite(v) for k, v in asdict(self).items() if k != 'name'):
            raise ValueError('Scenario assumptions must be finite numbers.')
        if self.gas_price_gbp_mwh_th < 0 or self.carbon_price_gbp_t < 0:
            raise ValueError('Fuel and carbon prices must be non-negative.')
        if self.scarcity_price_gbp_mwh < 0:
            raise ValueError('Scarcity price must be non-negative.')
        for k in ['demand_multiplier','wind_multiplier','solar_multiplier',
                  'nuclear_multiplier','imports_multiplier','gas_capacity_multiplier']:
            if getattr(self,k) < 0:
                raise ValueError(f'{k} must be non-negative.')
        return self


def costed_stack(scenario: Scenario, fleet: Optional[pd.DataFrame] = None) -> pd.DataFrame:
    scenario.validate()
    fleet = GAS_FLEET if fleet is None else fleet
    out = fleet.copy()
    required = ['technology', 'capacity_mw', 'efficiency', 'vom_gbp_mwh', 'co2_t_mwh']
    if any(c not in out for c in required) or out.empty:
        raise ValueError('Fleet must contain technology, capacity, efficiency, VOM and emissions intensity.')
    if out['technology'].isna().any() or out['technology'].duplicated().any():
        raise ValueError('Fleet technology names must be unique and non-empty.')
    values = out[required[1:]].apply(pd.to_numeric, errors='coerce')
    if not np.isfinite(values.to_numpy()).all() or (values[['capacity_mw', 'vom_gbp_mwh', 'co2_t_mwh']] < 0).any().any() or not values['efficiency'].between(0, 1, inclusive='right').all():
        raise ValueError('Invalid fleet assumptions: check capacities, efficiencies, costs and emissions.')
    out[required[1:]] = values
    out['capacity_mw'] *= scenario.gas_capacity_multiplier
    out['fuel_cost_gbp_mwh'] = scenario.gas_price_gbp_mwh_th / out['efficiency']
    out['carbon_cost_gbp_mwh'] = scenario.carbon_price_gbp_t * out['co2_t_mwh']
    out['marginal_cost_gbp_mwh'] = out['fuel_cost_gbp_mwh'] + out['carbon_cost_gbp_mwh'] + out['vom_gbp_mwh']
    return out.sort_values(['marginal_cost_gbp_mwh', 'technology']).reset_index(drop=True)


def dispatch(requirement_mw: float, stack: pd.DataFrame, scarcity_price: float = 3000.) -> dict:
    """Dispatch gas blocks to meet non-negative requirement; return shortage and emissions rate."""
    remaining = max(float(requirement_mw), 0.)
    dispatched = {}
    marginal = 'No gas required'
    price = 0.
    emissions_t_per_hour = 0.
    for row in stack.itertuples():
        output = min(remaining, float(row.capacity_mw))
        dispatched[row.technology] = output
        remaining -= output
        emissions_t_per_hour += output * float(row.co2_t_mwh)
        if output > 1e-8:
            marginal = row.technology
            price = float(row.marginal_cost_gbp_mwh)
    if remaining > 1e-8:
        marginal = 'Capacity shortfall'
        price = float(scarcity_price)
    return {'gas_mw': sum(dispatched.values()), 'unserved_mw': max(0., remaining),
            'marginal_technology': marginal, 'model_price_gbp_mwh': price,
            'gas_co2_t_per_hour': emissions_t_per_hour, **{f'dispatch_{k}':v for k,v in dispatched.items()}}


def _check_frame(df: pd.DataFrame):
    required = ['demand_proxy_mw','wind_mw','solar_mw','nuclear_mw','imports_mw','other_non_gas_mw']
    missing = [k for k in required if k not in df]
    if missing:
        raise ValueError(f'Missing model inputs: {missing}')
    if df.empty:
        raise ValueError('No data to model.')
    if not np.isfinite(df[required].apply(pd.to_numeric, errors='coerce').to_numpy()).all():
        raise ValueError('Missing input values. Clean/align data before dispatch.')
    return required


def run_scenario(data: pd.DataFrame, scenario: Scenario, fleet: Optional[pd.DataFrame] = None) -> pd.DataFrame:
    """Re-dispatch a historical/synthetic *supply proxy* under changed assumptions.

    Exogenous non-gas fuel output is scaled, not optimised. Historical FUELHH
    demand_proxy_mw is a metered supply-accounting proxy, NOT ATL or national load.
    """
    scenario.validate()
    _check_frame(data)
    stack = costed_stack(scenario, fleet)
    out = data.copy().reset_index(drop=True)
    out['scenario'] = scenario.name
    out['demand_scenario_mw'] = out['demand_proxy_mw'] * scenario.demand_multiplier
    for tech in ['wind','solar','nuclear','imports']:
        out[f'{tech}_scenario_mw'] = out[f'{tech}_mw'] * getattr(scenario, f'{tech}_multiplier')
    out['other_scenario_mw'] = out['other_non_gas_mw']
    out['non_gas_scenario_mw'] = (
        out['wind_scenario_mw'] + out['solar_scenario_mw'] +
        out['nuclear_scenario_mw'] + out['imports_scenario_mw'] + out['other_scenario_mw']
    )
    raw = out['demand_scenario_mw'] - out['non_gas_scenario_mw']
    out['raw_residual_mw'] = raw
    out['gas_requirement_mw'] = raw.clip(lower=0)
    out['non_gas_surplus_mw'] = (-raw).clip(lower=0)
    # This is an *unallocated* surplus, NOT measured renewable curtailment.
    out['surplus_energy_mwh'] = out['non_gas_surplus_mw'] * INTERVAL_HOURS
    dispatched = pd.DataFrame([
        dispatch(v, stack, scenario.scarcity_price_gbp_mwh)
        for v in out['gas_requirement_mw'].to_numpy()
    ])
    out = pd.concat([out, dispatched], axis=1)
    out['gas_energy_mwh'] = out['gas_mw'] * INTERVAL_HOURS
    out['unserved_energy_mwh'] = out['unserved_mw'] * INTERVAL_HOURS
    out['gas_emissions_tco2'] = out['gas_co2_t_per_hour'] * INTERVAL_HOURS
    return out


def capture_price(results: pd.DataFrame, generation_col: str) -> float:
    """Generation-weighted *modelled* price, not observed market capture price."""
    generation = results[generation_col].clip(lower=0)
    if generation.sum() == 0:
        return float('nan')
    return float(np.average(results['model_price_gbp_mwh'], weights=generation))


def metrics(results: pd.DataFrame) -> dict:
    price = results['model_price_gbp_mwh']
    return {
        'periods': len(results),
        'hours': len(results) * INTERVAL_HOURS,
        'average_model_price_gbp_mwh': float(price.mean()),
        'median_model_price_gbp_mwh': float(price.median()),
        'gas_generation_gwh': float(results['gas_energy_mwh'].sum()/1000),
        'gas_emissions_ktco2': float(results['gas_emissions_tco2'].sum()/1000),
        'unserved_energy_gwh': float(results['unserved_energy_mwh'].sum()/1000),
        'non_gas_surplus_gwh': float(results['surplus_energy_mwh'].sum()/1000),
        'wind_model_capture_gbp_mwh': capture_price(results,'wind_scenario_mw'),
        'solar_model_capture_gbp_mwh': capture_price(results,'solar_scenario_mw'),
        'gas_marginal_share_pct': float(100*results['marginal_technology'].str.contains('CCGT|OCGT').mean()),
        'shortfall_periods': int((results['unserved_mw'] > 0).sum()),
    }


def compare_scenarios(data: pd.DataFrame, scenarios: list[Scenario]) -> pd.DataFrame:
    rows = []
    for s in scenarios:
        rows.append({'scenario':s.name, **metrics(run_scenario(data,s))})
    return pd.DataFrame(rows)


def battery_backtest(results: pd.DataFrame, capacity_mwh: float = 200., power_mw: float = 100.,
                     roundtrip_efficiency: float = 0.88, low_quantile: float = .25,
                     high_quantile: float = .75) -> pd.DataFrame:
    """Simple rule-based price-taking battery backtest. No price feedback or capex.

    Charges below historical 25th-percentile modelled price, discharges above 75th.
    Thresholds are calculated in-sample: illustrative, not investable strategy.
    """
    if capacity_mwh <= 0 or power_mw <= 0 or not 0 < roundtrip_efficiency <= 1:
        raise ValueError('Battery capacity/power must be positive and efficiency in (0,1].')
    if not 0 <= low_quantile < high_quantile <= 1:
        raise ValueError('Invalid quantile thresholds.')
    low = results['model_price_gbp_mwh'].quantile(low_quantile)
    high = results['model_price_gbp_mwh'].quantile(high_quantile)
    eta = np.sqrt(roundtrip_efficiency)
    soc = 0.
    records=[]
    for p in results['model_price_gbp_mwh']:
        charged_grid = discharged_grid = 0.
        if p <= low:
            charged_grid = min(power_mw*INTERVAL_HOURS, (capacity_mwh-soc)/eta)
            soc += charged_grid*eta
        elif p >= high:
            discharged_grid = min(power_mw*INTERVAL_HOURS, soc*eta)
            soc -= discharged_grid/eta
        records.append({'price_gbp_mwh':p,'charge_mwh':charged_grid,
                        'discharge_mwh':discharged_grid,'soc_mwh':soc,
                        'cashflow_gbp':p*(discharged_grid-charged_grid)})
    out=pd.DataFrame(records)
    out['cumulative_cashflow_gbp']=out['cashflow_gbp'].cumsum()
    return out
