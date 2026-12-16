# GB electricity market economics: scenarios and gas dispatch

**Research question:** How might changes in fuel costs, carbon costs and renewable generation affect the gas-generation requirement, marginal cost and emissions in a simplified GB electricity system?

This research demonstration uses a real Elexon FUELHH generation sample as its starting point and hypothetical scenarios for the counterfactuals. The gas fleet, costs, efficiencies and emissions factors are illustrative. **The modelled marginal cost is not an observed wholesale price or a price forecast.**

## Historical gas and carbon inputs

![Observed short-term market index and gas cost using historical input proxies](figures/historical_input_costs.png)

I also run a retrospective version using real **daily gas system-average prices**, official **monthly UK ETS allowance futures averages**, and £18/tCO₂ carbon-price support. Fleet capacities, efficiencies, operating costs and emissions factors remain illustrative. The inputs are proxies for market conditions, not the prices actually paid by each plant.

| Week | Mean gas SAP (£/MWh thermal) | UKA monthly average (£/tCO₂) | Mean modelled cost (£/MWh) | Mean observed APXMIDP (£/MWh) |
|---|---:|---:|---:|---:|
| High-wind winter, 21–27 Jan | 34.67 | 68.26 | 92.47 | 96.70 |
| Summer, 13–19 Jul | 45.69 | 58.68 | 107.42 | 111.06 |
| September, 1–7 Sep | 61.89 | 60.17 | 135.50 | 110.84 |
| Low-wind autumn, 5–11 Nov | 73.61 | 63.52 | 174.76 | 218.08 |

The gas series is the on-the-day balancing-market system average, not a day-ahead NBP contract; the allowance series is a monthly average of December futures. The model adds £18/tCO₂ for carbon-price support. Monthly carbon averages and daily SAP are applied retrospectively: neither is necessarily known when electricity is traded. This is not a real-time forecast, trading backtest, plant-cost reconstruction or validation of APXMIDP. See [input definitions, date alignment and limitations](docs/historical_inputs.md).

## Historical price context: fixed illustrative inputs

![Elexon market index and illustrative gas-stack costs for four weeks](figures/historical_price_context.png)

I compared the simplified gas-stack cost with Elexon's APXMIDP short-term market index across four retrospectively selected 2026 weeks. Each week has 336 half-hour periods and 336 positive-volume price observations. The gas and carbon prices and fleet are fixed illustrative assumptions across all four weeks; the observed index is not a day-ahead price and the cost proxy is not a forecast of it.

| Week | Mean metered wind (MW) | Mean gas-cost proxy (£/MWh) | Mean APXMIDP (£/MWh) | Observed price range (£/MWh) |
|---|---:|---:|---:|---:|
| High-wind winter, 21–27 Jan | 14,912 | 70.51 | 96.70 | 62.33–134.72 |
| Summer example, 13–19 Jul | 5,184 | 69.81 | 111.06 | 4.00–194.60 |
| September example, 1–7 Sep | 10,108 | 69.57 | 110.84 | −23.28–208.37 |
| Low-wind autumn, 5–11 Nov | 3,075 | 77.90 | 218.08 | 145.39–498.16 |

The index varies much more than the proxy; the November week has the lowest metered wind and highest mean index in this selection. The weeks differ in many other ways, so this is not evidence that wind alone caused the price difference. High and low wind were selected after inspecting the archive and are not representative estimates for the full year. See [period selection and assumptions](docs/historical_comparison.md).

## Scenario results for the September week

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

The original introductory synthetic simulator is retained in this repository as `merit_order.py` and `notebooks/merit_order_simulator.ipynb`. It is a separate teaching model with its own assumptions; the scenario results above come from `analysis.py` and `grid_insight/`. Earlier figures are preserved under `legacy/figures/` and do not show the current analysis.

## Reproduce

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python analysis.py
python plot_results.py
python multi_period.py
python plot_periods.py
python historical_input_analysis.py
python plot_historical_inputs.py
python -m unittest discover -s tests -v
```

The included sample works offline. `grid_insight.data.historical_data` can fetch other periods from Elexon with internet access; API changes, revisions or missing records can affect a rerun. The output CSV is in `outputs/`.

## Model boundary

FUELHH is a metered operational subset, not total national demand; embedded generation may be missing. The demand input here is an accounting supply proxy. Baseline gas equals observed gas by construction and is **not an independent validation**. Non-gas outputs are scaled rather than economically dispatched. This is not unit commitment, a balancing model or a complete market simulation. Non-gas surplus is not measured curtailment; the scarcity value is an explicit assumption.

The [commercial briefing](docs/commercial_brief.md) explains what these scenarios can and cannot support. The [data and assumptions](docs/data_sources.md) note describes sources, price context and limitations. Forecasting is a separate research project.

## Data attribution

Contains BMRS data © Elexon Limited copyright and database right 2025–2026. Data is subject to the [BMRS data licence](https://www.elexon.co.uk/bsc/data/balancing-mechanism-reporting-agent/copyright-licence-bmrs-data/) and API use to [Elexon's API terms](https://www.elexon.co.uk/bsc/data/balancing-mechanism-reporting-agent/copyright-licence-use-bmrs-api/). This independent project is not endorsed by Elexon. The software licence does not override data terms.
