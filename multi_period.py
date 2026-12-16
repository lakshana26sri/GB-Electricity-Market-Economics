"""Fetch and analyse selected FUELHH/MID weeks; data and results are cached.

Selection is retrospective and descriptive, not an out-of-sample price test.
"""
from datetime import datetime, timezone
from pathlib import Path
import json
import pandas as pd
from grid_insight.data import historical_data
from grid_insight.model import Scenario, run_scenario
from grid_insight.prices import market_index, align_market_index

ROOT = Path(__file__).resolve().parent
PERIODS = [
    ('High wind (winter)', '2026-01-21', '2026-01-27'),
    ('Summer example', '2026-07-13', '2026-07-19'),
    ('September example', '2026-09-01', '2026-09-07'),
    ('Low wind (autumn)', '2026-11-05', '2026-11-11'),
]


def main():
    rows = []
    output = ROOT / 'outputs'
    output.mkdir(exist_ok=True)
    for label, start, end in PERIODS:
        data = historical_data(start, end, cache_dir=ROOT/'data/cache')
        price_path = ROOT/'data/cache'/f'mid_apxmidp_{start}_{end}.csv'
        if price_path.exists():
            prices = pd.read_csv(price_path)
        else:
            prices = market_index(start, end)
            prices.to_csv(price_path, index=False)
        merged = align_market_index(run_scenario(data, Scenario()), prices)
        merged['period'] = label
        merged.to_csv(output / f'period_{start}_{end}.csv.gz', index=False, compression='gzip')
        matched = merged.dropna(subset=['observed_mid_gbp_mwh'])
        rows.append({'period': label, 'start': start, 'end': end,
                     'settlement_periods': len(merged), 'price_observations': len(matched),
                     'mean_wind_mw': merged.wind_mw.mean(),
                     'mean_cost_proxy_gbp_mwh': merged.model_price_gbp_mwh.mean(),
                     'mean_observed_mid_gbp_mwh': matched.observed_mid_gbp_mwh.mean(),
                     'cost_proxy_min': merged.model_price_gbp_mwh.min(),
                     'cost_proxy_max': merged.model_price_gbp_mwh.max(),
                     'mid_min': matched.observed_mid_gbp_mwh.min(),
                     'mid_max': matched.observed_mid_gbp_mwh.max(),
                     'share_first_gas_block_pct': 100*(merged.marginal_technology == 'Efficient CCGT').mean(),
                     'gas_generation_gwh': merged.gas_energy_mwh.sum()/1000,
                     'gas_emissions_kt': merged.gas_emissions_tco2.sum()/1000})
        print(label, len(merged), 'MID', len(matched), flush=True)
    summary = pd.DataFrame(rows)
    summary.to_csv(output/'period_comparison.csv', index=False)
    print(summary.round(2).to_string(index=False))
    (output/'multi_period_metadata.json').write_text(json.dumps({
        'generated_utc': datetime.now(timezone.utc).isoformat(), 'periods': PERIODS,
        'note': 'Cached data may predate this run. Compare assumptions and source retrieval logs.'
    }, indent=2)+'\n')


if __name__ == '__main__':
    main()
