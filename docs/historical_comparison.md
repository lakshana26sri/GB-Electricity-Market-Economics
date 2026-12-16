# Four-week market context and assumptions

## Period selection

The high- and low-wind weeks were selected retrospectively from the available FUELHH archive for 1 January–29 November 2026. For each day with 48 wind periods, I computed mean wind output, then a seven-consecutive-day rolling average, excluding windows with missing or non-48-period days. The highest eligible window ended 27 January and the lowest ended 11 November. This selection excludes clock-change days and any missing archive days and should not be described as a full-year maximum or minimum. The 13–19 July week is a summer example and 1–7 September is the original cached example; they were not selected as seasonal extremes. This is descriptive selection, not a pre-registered or representative sample.

Generation and market-index data were retrieved from Elexon on 16 December 2026, except the September FUELHH sample, which was previously cached. The scripts retain cleaned cached inputs. FUELHH data are operational and can be revised. Four weeks have 336 settlement periods each and 336 APXMIDP records with positive volume each. No observations are interpolated. The joined output and per-week data are under `outputs/` and `data/cache/`.

## How to read the comparison

APXMIDP is an observed short-term Market Index Data series, not a day-ahead auction price. Elexon's [Market Index Definition Statement](https://bscdocs.elexon.co.uk/bsc-module/category-3-documents/market-index-definition-statement) describes its role in the imbalance-price methodology. The model line is a gas marginal-cost proxy from a fixed assumed fleet and fixed fuel/carbon prices; it omits other price-setting technologies, bidding, scarcity dynamics, hedging, intertemporal decisions and network constraints. It cannot reproduce negative market prices as a matter of model design. Comparing the two is context for model limitations, not a like-for-like price forecast validation.

The low-wind week has higher prices and gas generation than the other selected weeks, but gas prices, demand, outages and other conditions may differ. Four hand-picked or retrospectively selected weeks cannot identify a causal wind effect or establish a general price relationship.

## Fleet and cost evidence

The cost structure (fuel, carbon, variable operations and efficiency) is consistent with factors described in [DESNZ Electricity Generation Costs 2025](https://www.gov.uk/government/publications/electricity-generation-costs-2025). DESNZ's published LCOE estimates include lifetime costs and should **not** be substituted for this short-run cost proxy. The four stack blocks, capacities, efficiencies, variable operating costs, emissions factors, and £30/MWh thermal gas and £45/tCO₂ carbon inputs are illustrative and are not claimed as sourced plant-specific or historic values.

As a broad engineering sense-check only, [large-combustion plant guidance](https://www.legislation.gov.uk/eudn/2017/1442/annex/data.xht?view=snippet&wrap=true) lists combined-cycle efficiency ranges for specified plant sizes and operating conditions. Its basis and coverage must be checked before numerical comparison; it does not validate the assumed 58%, 52% or 46% blocks, nor the OCGT assumption. Government [2026 greenhouse-gas conversion factors](https://www.gov.uk/government/publications/greenhouse-gas-reporting-conversion-factors-2026) are a source for future fuel-emissions calibration; fuel energy and electric output, gross/net calorific value, CO₂ and CO₂e must not be mixed. Modelled block emissions intensities remain assumptions.

The next meaningful upgrade is time-aligned independently sourced gas and carbon prices, available capacity and documented unit-level heat rates, with consistent calorific-value and emissions bases. It is not justified to fit assumptions to these four selected weeks and claim an unbiased out-of-sample validation.
