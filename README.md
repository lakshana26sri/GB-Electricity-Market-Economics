# GB electricity market economics: scenarios and gas dispatch

**Research question:** How might changes in fuel costs, carbon costs and renewable generation affect the gas-generation requirement, marginal cost and emissions in a simplified GB electricity system?

This research demonstration uses a real Elexon FUELHH generation sample as its starting point and hypothetical scenarios for the counterfactuals. The gas fleet, costs, efficiencies and emissions factors are illustrative. **The modelled marginal cost is not an observed wholesale price or a price forecast.**

## Findings for the included sample

![Illustrative scenario cost and emissions comparison](figures/scenario_comparison.png)

For 1–7 September 2026, the included example contains 336 half-hour periods. The table is reproducible with `python analysis.py`.

| Scenario | Mean cost proxy (£/MWh) | Gas generation (GWh) | Modelled gas emissions (ktCO₂) |
|---|---:|---:|---:|
| Base | 69.57 | 809.62 | 267.18 |
| Gas cost +30% | 85.09 | 809.62 | 267.18 |
| Carbon cost +30% | 74.03 | 809.62 | 267.18 |
| Wind generation −20% | 69.57 | 1,149.25 | 379.25 |
| Stress: supply proxy +30% | 71.82 | 2,013.07 | 668.63 |

Every base-case period selects the first gas block, so the model produces a flat cost proxy. Lower wind increases the calculated gas requirement but does not move it into a more expensive block in this example. This is a finding about the chosen model and week—not evidence that actual market prices were flat or unaffected by wind. Fuel and carbon cost scenarios change assumed marginal costs while the generation volumes are held by the dispatch assumptions.

The +30% proxy scenario is an extreme modelling stress, not a plausible forecast or an observed demand shock. It moves 86 of 336 periods to the second gas block, illustrating why the model's cost proxy changes only when an assumed capacity threshold is crossed. The input being scaled is a FUELHH supply proxy, not actual national demand.

The model also includes generation-weighted **modelled** capture-price calculations and a simple in-sample battery exercise. Neither is observed revenue. The battery excludes capital costs, degradation, price feedback and other revenue streams; it is not a financial appraisal.

The original introductory synthetic simulator is retained in this repository as `merit_order.py` and `notebooks/merit_order_simulator.ipynb`. It is a separate teaching model with its own assumptions; the scenario results above come from `analysis.py` and `grid_insight/`. Other older files in `figures/` were produced by earlier versions and do not show the new scenarios.

## Reproduce

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python analysis.py
python plot_results.py
python -m unittest discover -s tests -v
```

The included sample works offline. `grid_insight.data.historical_data` can fetch other periods from Elexon with internet access; API changes, revisions or missing records can affect a rerun. The output CSV is in `outputs/`.

## Model boundary

FUELHH is a metered operational subset, not total national demand; embedded generation may be missing. The demand input here is an accounting supply proxy. Baseline gas equals observed gas by construction and is **not an independent validation**. Non-gas outputs are scaled rather than economically dispatched. This is not unit commitment, a balancing model or a complete market simulation. Non-gas surplus is not measured curtailment; the scarcity value is an explicit assumption.

The [commercial briefing](docs/commercial_brief.md) explains what these scenarios can and cannot support. The [data and assumptions](docs/data_sources.md) note describes sources, price context and limitations. Forecasting is a separate research project.

## Data attribution

Contains BMRS data © Elexon Limited copyright and database right 2025–2026. Data is subject to the [BMRS data licence](https://www.elexon.co.uk/bsc/data/balancing-mechanism-reporting-agent/copyright-licence-bmrs-data/) and API use to [Elexon's API terms](https://www.elexon.co.uk/bsc/data/balancing-mechanism-reporting-agent/copyright-licence-use-bmrs-api/). This independent project is not endorsed by Elexon. The software licence does not override data terms.
