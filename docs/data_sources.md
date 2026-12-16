# Data and assumptions

The included sample is Elexon FUELHH generation by fuel for 1–7 September 2026, converted to half-hourly settlement periods. The model checks coverage and gas records but cannot establish completeness of every fuel category; signed interconnector flows are preserved. Historical observations may be revised. [Elexon API documentation](https://developer.data.elexon.co.uk/).

Gas and carbon prices, fuel efficiencies, fleet capacity, operating costs and emissions intensities in `grid_insight/model.py` are illustrative rather than observed plant-specific or historical prices. The historical supply-accounting proxy is not national demand. See the README for model boundaries and BMRS licence attribution.

`grid_insight/prices.py` can retrieve Elexon's APXMIDP short-term market index. That index and the modelled gas-stack cost differ in scope and timing; a comparison is contextual and not validation of a day-ahead or wholesale-price forecast.

The [four-week comparison](historical_comparison.md) documents period selection, retrieval, relevant DESNZ and Elexon sources, assumptions and remaining calibration gaps.
