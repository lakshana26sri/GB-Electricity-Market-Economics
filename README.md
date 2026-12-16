# UK-style electricity merit-order simulator

A compact **educational simulation** of hourly dispatch, marginal generation cost and emissions. Demand, wind and solar are synthetic; capacities and cost assumptions are illustrative. This is not a forecast or a validated model of GB market prices.

## Question

How do renewable output, demand and carbon costs affect dispatch and the cost of the marginal thermal generator in a simplified power system?

The model produces one-day and seven-day examples using a reproducible random seed. It assumes nuclear runs at up to 95% of its illustrative capacity, curtailed if demand is lower. Available wind and solar are then used up to remaining demand, with surplus curtailed proportionally. Gas and coal are dispatched by variable cost plus carbon cost, subject to their capacity limits. If supply is insufficient, unserved demand is recorded and the cost proxy is left undefined rather than inventing a scarcity price.

For example, at a carbon cost of €80/tCO₂, gas costs €83/MWh and coal €162/MWh under the included assumptions. If coal is needed, coal sets the cost proxy; if all available generation is insufficient, the model reports a shortage. These values are examples, not sourced market observations or claims about current UK prices. Emissions are calculated from dispatched generation and assumed intensities.

## Run the model

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install jupyter
jupyter notebook notebooks/merit_order_simulator.ipynb
```

From the project root, run the checks with `python -m unittest discover -s tests -v`. The notebook imports the reusable model in `merit_order.py`.

## Assumptions and limits

- The simulated system is simplified and uses euros for its illustrative inputs. It is not calibrated to a particular historical GB period; its output is not an observed wholesale or market-clearing price.
- Nuclear is treated as must-run except when demand is lower. This is a modelling simplification, not a representation of actual plant constraints or market bidding. When renewables are marginal the proxy is zero; nuclear-only supply uses its assumed variable cost. Storage, imports, unit commitment, network constraints, start-up costs and market bids are excluded.
- Demand and renewable profiles are generated, not retrieved from Elexon. No comparison against real market prices is made. Coal is retained as a hypothetical technology for teaching the dispatch logic.
- One-hour periods make MW values numerically equivalent to MWh per period. The `emissions_t` column reports tonnes for each hour.

This introductory simulator demonstrates the dispatch concept. The separate GB Power Market Research project uses historical Elexon data for scenario analysis and explores experimental gas-generation forecasting; its model and results are different.

The existing `figures/` images were produced by an earlier version and are retained as historical artifacts; they do not show the corrected model. Run the updated notebook to generate current figures.
