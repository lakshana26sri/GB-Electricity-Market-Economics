"""Retrospective price-proxy scenario: daily ONS SAP, monthly UKA and CPS."""
from dataclasses import replace
from pathlib import Path
import pandas as pd
from grid_insight.data import historical_data
from grid_insight.model import Scenario, run_scenario
from grid_insight.prices import align_market_index
from multi_period import PERIODS

ROOT = Path(__file__).resolve().parent
CPS_GBP_TCO2 = 18.0


def apply_price_inputs(data, gas, carbon):
    gas = gas.copy()
    carbon = carbon.copy()
    if gas.reported_date.duplicated().any() or carbon.month.duplicated().any():
        raise ValueError('Duplicate gas dates or carbon months')
    data = data.copy()
    data['month'] = data.settlement_date.str[:7]
    data = data.merge(gas, left_on='settlement_date', right_on='reported_date', how='left', validate='many_to_one')
    data = data.merge(carbon, on='month', how='left', validate='many_to_one')
    if data[['sap_gbp_per_mwh', 'uka_gbp_tco2']].isna().any().any():
        raise ValueError('Historical gas or carbon prices missing; no fallback or interpolation')
    if (data[['sap_gbp_per_mwh', 'uka_gbp_tco2']] < 0).any().any():
        raise ValueError('Negative gas or allowance prices are not supported by the model')
    parts = []
    for _, day in data.groupby('settlement_date', sort=True):
        scenario = replace(Scenario(), name='Historical input proxies',
                           gas_price_gbp_mwh_th=float(day.sap_gbp_per_mwh.iloc[0]),
                           carbon_price_gbp_t=float(day.uka_gbp_tco2.iloc[0]) + CPS_GBP_TCO2)
        parts.append(run_scenario(day, scenario))
    return pd.concat(parts, ignore_index=True)


def main():
    gas = pd.read_csv(ROOT/'data/cache/ons_daily_gas_sap_2026.csv')
    carbon = pd.read_csv(ROOT/'data/cache/uk_ets_monthly_futures_2026.csv')
    out = ROOT/'outputs'; rows=[]
    for label,start,end in PERIODS:
        data = historical_data(start, end, cache_dir=ROOT/'data/cache')
        data = apply_price_inputs(data, gas, carbon)
        observed = pd.read_csv(ROOT/'data/cache'/f'mid_apxmidp_{start}_{end}.csv')
        joined = align_market_index(data, observed)
        joined.to_csv(out/f'historical_inputs_{start}_{end}.csv.gz', index=False, compression='gzip')
        rows.append({'period':label, 'start':start, 'end':end, 'periods':len(joined),
                     'gas_sap_gbp_mwh_average':joined.sap_gbp_per_mwh.mean(),
                     'uka_gbp_t_average':joined.uka_gbp_tco2.mean(),
                     'cps_gbp_t':CPS_GBP_TCO2,
                     'mean_model_cost_gbp_mwh':joined.model_price_gbp_mwh.mean(),
                     'mean_observed_mid_gbp_mwh':joined.observed_mid_gbp_mwh.mean(),
                     'matched_mid_periods':joined.observed_mid_gbp_mwh.notna().sum()})
    result=pd.DataFrame(rows)
    result.to_csv(out/'historical_input_comparison.csv',index=False)
    print(result.round(2).to_string(index=False))


if __name__ == '__main__':
    main()
