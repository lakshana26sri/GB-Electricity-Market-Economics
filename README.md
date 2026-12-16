# GB Electricity Market Economics

As the generation mix changes, electricity market economics depend on both the cost of generating power and the availability of different energy sources. I developed a simplified merit-order model in Python to explore how gas and carbon prices, renewable output and supply conditions affect gas generation, marginal costs and emissions in Great Britain.

The project combines **1,344 half-hourly observations across four selected weeks in 2026** with historical gas and carbon price inputs, observed electricity market prices and hypothetical scenarios.

## Key findings

### Historical market conditions

I compared modelled gas marginal generation costs with the observed Elexon short-term electricity market index across four periods, using historical proxies for gas and carbon prices.

![Observed short-term market index and modelled generation costs for four weeks](figures/historical_input_costs.png)

| Period (2026) | Modelled cost (£/MWh) | Observed index (£/MWh) |
| :--- | ---: | ---: |
| 21–27 January – high wind | 92.47 | 96.70 |
| 13–19 July – summer | 107.42 | 111.06 |
| 1–7 September | 135.50 | 110.84 |
| 5–11 November – low wind | 174.76 | 218.08 |

November had the highest observed mean electricity price of the four weeks, coinciding with higher gas input prices and low wind conditions. However, the model underestimates the November market index and overestimates it in September. The comparison illustrates why fuel-cost fundamentals are useful for understanding market conditions, but insufficient to explain wholesale prices on their own. The selected weeks differ in several respects, so their price differences cannot be attributed to wind alone.

### Sensitivity to fuel costs and renewable generation

In a separate illustrative September scenario, I varied individual inputs while holding other assumptions constant to examine their effects on generation economics.

| Scenario | Mean modelled cost (£/MWh) | Gas generation (GWh) | Gas emissions (ktCO₂) |
| :--- | ---: | ---: | ---: |
| Base case | 69.57 | 809.62 | 267.18 |
| Gas price +30% | 85.09 | 809.62 | 267.18 |
| Carbon price +30% | 74.03 | 809.62 | 267.18 |
| Wind output −20% | 69.57 | 1,149.25 | 379.25 |

- **Fuel and carbon exposure:** a 30% rise in the assumed gas price increases modelled marginal cost by 22.3%, while a 30% carbon price rise increases it by 6.4%.
- **Renewable availability:** reducing wind generation by 20% increases the modelled gas requirement by 42%, with a corresponding increase in gas emissions. The marginal cost is unchanged because the same assumed gas block remains marginal.
- **Capacity constraints:** an extreme 30% increase in the operational supply proxy moves 86 of 336 periods onto a more expensive gas block, illustrating the effect of crossing an assumed capacity threshold.

These results distinguish the **cost** of gas-fired generation from the **quantity** required to meet the remaining supply requirement. The flat marginal cost in the wind scenario is a consequence of the simplified model, not a prediction that real market prices would remain unchanged.

## Approach

1. Use Elexon generation data to construct a half-hourly operational supply proxy.
2. Estimate gas dispatch and marginal generation costs using illustrative plant capacities, efficiencies, fuel costs and carbon emissions factors.
3. Compare the costs with observed APXMIDP electricity market-index prices, using daily ONS gas system-average prices, monthly UK ETS futures averages and indicative carbon price support.
4. Test alternative fuel, carbon and renewable-generation scenarios to explore cost, generation and emissions sensitivities.

The model estimates a marginal generation-cost proxy, **not a wholesale electricity price forecast**. Baseline gas generation equals observed gas by construction, and FUELHH is a metered operational subset rather than total national demand. Plant parameters are illustrative; the historical price inputs may not reflect actual procurement costs and include information unavailable at the time of trading. Gas-day alignment and calorific-value conventions also need further verification. The four retrospectively selected weeks are not representative of the entire year.

## Further analysis and reproducibility

| Resource | Contents |
| :--- | :--- |
| [Commercial briefing](docs/commercial_brief.md) | Scenario interpretation and commercial implications |
| [Historical inputs](docs/historical_inputs.md) | Gas and carbon price sources and assumptions |
| [Historical comparison](docs/historical_comparison.md) | Period selection and market-index comparison |
| [Scenario results](outputs/scenario_comparison.csv) | Generation, cost and emissions sensitivities |
| [Historical results](outputs/historical_input_comparison.csv) | Four-week comparison |

To reproduce the scenario analysis and historical figures:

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

On Windows, activate with `.venv\Scripts\activate`. Included data supports the selected weeks offline; fetching different periods requires internet access. The original synthetic teaching simulator in `merit_order.py` and `notebooks/` is separate from the historical analysis. Earlier figures are retained in repository history; battery and capture-price illustrations are not actual revenue or investment appraisals.

## Data and attribution

Contains BMRS data © Elexon Limited copyright and database right 2025–2026, subject to the [BMRS data licence](https://www.elexon.co.uk/bsc/data/balancing-mechanism-reporting-agent/copyright-licence-bmrs-data/) and [API terms](https://www.elexon.co.uk/bsc/data/balancing-mechanism-reporting-agent/copyright-licence-use-bmrs-api/). ONS and UK ETS Authority price data are Crown copyright under the [Open Government Licence](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/); source definitions are in [historical inputs](docs/historical_inputs.md). The software licence does not override data terms. This independent project is not endorsed by Elexon.
