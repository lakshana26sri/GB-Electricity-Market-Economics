# Retrospective historical gas and carbon inputs

This alternative model run uses publicly available historical **proxies** for fuel and carbon prices; it does not claim to reconstruct any generator's actual procurement cost or emissions liability. The original fixed-input comparison remains available and unchanged.

## Gas

The [ONS System Average Price of gas dataset](https://www.ons.gov.uk/economy/economicoutputandproductivity/output/datasets/systemaveragepricesapofgas), 10 December 2026 edition, reports daily system-average gas prices sourced from National Gas Transmission, in pence per kWh. The price describes gas traded in the on-the-day balancing market, not a day-ahead or forward NBP price. ONS notes that balancing-market prices can be affected by within-day extremes; generators may procure through other products. Crown copyright, Open Government Licence v3.0.

The 28 selected daily values were extracted from `1.Daily SAP Gas`, column `SAP actual day`, without interpolation. We multiply p/kWh by 10 to get £/MWh thermal: 1 p/kWh = £10/MWh. Workbook SHA-256: `8c1d98c0f740091d23bf4fb470eed7d10bc9beb362eb31cd4768fa55fe4d2503`. The input file preserves both the original and converted values. Each ONS date label is matched to the electricity settlement date as a coarse daily proxy; gas-day versus electricity-day boundary alignment is not independently resolved. ONS units and the model's assumed efficiencies may have differing gross/net calorific-value bases. We do not claim a precise heat-rate calculation until that basis is verified.

## Carbon

The [UK ETS Authority monthly price table](https://www.gov.uk/government/publications/taking-part-in-the-uk-emissions-trading-scheme-markets/cost-containment-mechanism-ccm-trigger-prices-and-average-monthly-prices-full-table) publishes arithmetic monthly averages of relevant December UKA futures settlement prices. For January, July, September and November 2026, the values are £68.26, £58.68, £60.17 and £63.52 per tonne respectively. They are copied from the row whose final monitoring month is the month in question. Values are held constant within each calendar month; they are not daily or spot observations. Crown copyright, Open Government Licence v3.0.

The UK Government states that GB carbon-price support is [£18/tCO₂](https://www.gov.uk/government/publications/uk-emissions-trading-scheme-and-carbon-price-support-apply-for-compensation/compensation-for-the-indirect-costs-of-the-uk-ets-and-the-cps-mechanism-guidance-for-applicants); the model adds this indicative amount to the UKA value and multiplies the result by each illustrative block's assumed emissions intensity. Real tax liability depends on fuel quantity, tax rates, exemptions and plant circumstances; this is an approximation.

## Timing, inputs and reproduction

Daily SAP is a realised daily statistic and each UKA average uses the whole month, including dates after the modelled settlement period. Both are therefore **look-ahead information** if interpreted as a forecast. This is a retrospective sensitivity analysis only; no forecasting performance, trading performance or like-for-like price validation is claimed. Elexon's APXMIDP is a separate short-term market index, with a different market definition and time scope. Differences may reflect procurement, bidding, operating constraints, other technologies and many other factors.

Run `python historical_input_analysis.py`, followed by `python plot_historical_inputs.py`. Price inputs are fixed in `data/cache/`; missing or duplicate gas days or carbon months fail explicitly. The selected weeks, Elexon sample and observed price data are documented in `historical_comparison.md`. The model uses the same retained merit-order code with day-specific `Scenario` parameters. See `outputs/historical_input_comparison.csv` and the settlement-period compressed CSVs for reproducible results.

Remaining limitations include illustrative plant characteristics and availability, the aggregate supply proxy, missing behind-the-meter generation, unresolved heat-rate/calorific basis and gas-day mapping, absence of actual plant fuel contracts or carbon hedges, and month-averaged carbon prices. These constraints preclude a claim of validated historical marginal costs.
