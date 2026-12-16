# GB electricity market economics

**How might gas prices, carbon costs and renewable output affect electricity generation economics?** This Python project combines Elexon generation and market-index data with a simplified gas-fleet model to explore historical conditions and hypothetical scenarios.

The model estimates a **marginal generation-cost proxy**, not an observed wholesale electricity price or a price forecast. Plant capacities, efficiencies, emissions factors and operating costs are illustrative.

## What I found

![Observed short-term market index and gas cost using historical input proxies](figures/historical_input_costs.png)

I compared four selected 2026 weeks using daily gas system-average prices, monthly UK ETS allowance futures averages and an approximate carbon-price-support charge. All 1,344 half-hour periods had positive-volume APXMIDP price observations.

| Week | Mean modelled cost (£/MWh) | Mean observed APXMIDP (£/MWh) |
|---|---:|---:|
| High-wind winter, 21–27 Jan | 92.47 | 96.70 |
| Summer, 13–19 Jul | 107.42 | 111.06 |
| September, 1–7 Sep | 135.50 | 110.84 |
| Low-wind autumn, 5–11 Nov | 174.76 | 218.08 |

The model follows changes in the chosen input prices but does not reproduce all variations in the observed short-term market index. The low-wind November week also had the highest mean observed price in this selection, but the weeks differ in other ways: this comparison does **not** establish that wind alone caused the difference.

In a separate illustrative September scenario, reducing wind output by 20% raises modelled gas generation from **809.62 to 1,149.25 GWh**. The modelled cost remains £69.57/MWh because the same assumed gas block remains marginal. This explains the model's flat line; it is not a conclusion that actual prices would be unchanged.

## How it works

1. Build a half-hourly operational supply proxy from historical Elexon FUELHH fuel data.
2. Scale selected non-gas generation for a hypothetical scenario and dispatch an assumed gas fleet against the remaining requirement.
3. Calculate a gas marginal-cost proxy, modelled generation and emissions; compare the proxy with Elexon's observed APXMIDP index for context.
4. Explore fixed illustrative cost scenarios and a separate retrospective run using historical input-price proxies.

The gas input is ONS's **on-the-day balancing-market system average**, not necessarily the contract a generator purchased. Carbon inputs are **monthly averages of UKA futures** plus approximate carbon-price support. They include information unavailable at some historical trading times. Plant parameters are not calibrated to individual stations; gas-day alignment and calorific-value bases need further verification. APXMIDP is a short-term market index, so the chart is not like-for-like forecast validation.

The Elexon series is an operational metered subset, not total national demand. Baseline gas equals observed gas by construction and is not independent validation. The four weeks were retrospectively selected and are not representative of the whole year. See [historical inputs and limitations](docs/historical_inputs.md) and [period selection and assumptions](docs/historical_comparison.md).

## Where to look

| I want to… | Start here |
|---|---|
| Understand the commercial implications | [Commercial briefing](docs/commercial_brief.md) |
| Inspect historical input prices and limitations | [Historical inputs](docs/historical_inputs.md) |
| See how the four weeks were chosen | [Historical comparison](docs/historical_comparison.md) |
| Explore fixed-input scenarios | Run `analysis.py`, then `plot_results.py` |
| Inspect the model code | `grid_insight/model.py` |

The original synthetic teaching simulator remains in `merit_order.py` and `notebooks/`; it is separate from the real-data scenario model. Older figures are available in the repository history and are not evidence of the current results. Battery and renewable capture-price calculations are modelled illustrations, not actual revenue or investment appraisals.

## Run the project

From this folder, with Python installed:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s tests -v
python analysis.py
python plot_results.py
python multi_period.py
python plot_periods.py
python historical_input_analysis.py
python plot_historical_inputs.py
```

On Windows, use `.venv\Scripts\activate` instead. The included cleaned data supports the four-week analysis offline. Fetching other periods requires internet access; historical API revisions may change results. Scripts write results to `outputs/`.

## Data and attribution

Contains BMRS data © Elexon Limited copyright and database right 2025–2026, subject to the [BMRS data licence](https://www.elexon.co.uk/bsc/data/balancing-mechanism-reporting-agent/copyright-licence-bmrs-data/) and [API terms](https://www.elexon.co.uk/bsc/data/balancing-mechanism-reporting-agent/copyright-licence-use-bmrs-api/). The ONS and UK ETS Authority price data are Crown copyright under the [Open Government Licence](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/); see the source links and definitions in [historical inputs](docs/historical_inputs.md). This independent project is not endorsed by Elexon. The software licence does not override data terms.
