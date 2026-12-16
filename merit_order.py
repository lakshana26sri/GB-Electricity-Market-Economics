"""Illustrative hourly dispatch; all inputs and prices are synthetic."""
import numpy as np
import pandas as pd

TECHNOLOGIES = pd.DataFrame([
    ("Wind", 28000, 0, 0), ("Solar", 14000, 0, 0),
    ("Nuclear", 5000, 10, 0), ("Gas", 25000, 55, 0.35),
    ("Coal", 1000, 90, 0.9),
], columns=["technology", "capacity_mw", "variable_cost", "emissions_intensity"])


def profiles(hours=168, seed=42):
    """Synthetic profiles, starting on a Monday. Demand is MW."""
    rng = np.random.default_rng(seed)
    t = np.arange(hours)
    wind = np.clip(0.55 + 0.18 * np.sin(2 * np.pi * t / 168) + rng.normal(0, 0.025, hours), 0, 1)
    solar = np.clip(np.sin(np.pi * ((t % 24) - 6) / 12), 0, 1)
    h = t % 24
    shape = 1 + 0.6 * np.exp(-0.5 * (h - 8)**2 / 4) + 0.8 * np.exp(-0.5 * (h - 18)**2 / 6)
    # Normalise against the complete 24-hour profile, including partial days.
    clock = np.arange(24)
    normaliser = (1 + 0.6 * np.exp(-0.5 * (clock - 8)**2 / 4) + 0.8 * np.exp(-0.5 * (clock - 18)**2 / 6)).mean()
    demand = 30000 * shape / normaliser * np.where((t // 24) % 7 >= 5, 0.95, 1)
    return pd.DataFrame({"demand_mw": demand, "wind_factor": wind, "solar_factor": solar})


def dispatch(demand_mw, wind_factor, solar_factor, carbon_price=80, technologies=TECHNOLOGIES):
    """Return constrained dispatch and the marginal cost, or NaN under shortage.

    Nuclear is treated as must-run up to demand; renewable surplus is curtailed.
    The remaining nuclear is also constrained off if demand falls below it.
    Thermal plants are ordered by variable plus carbon cost.
    """
    if demand_mw < 0 or not (0 <= wind_factor <= 1 and 0 <= solar_factor <= 1):
        raise ValueError("Demand must be non-negative and capacity factors in [0, 1]")
    tech = technologies.set_index("technology")
    avail_wind = float(tech.loc["Wind", "capacity_mw"] * wind_factor)
    avail_solar = float(tech.loc["Solar", "capacity_mw"] * solar_factor)
    nuclear = min(float(tech.loc["Nuclear", "capacity_mw"] * 0.95), demand_mw)
    renewable = min(avail_wind + avail_solar, demand_mw - nuclear)
    fraction = renewable / (avail_wind + avail_solar) if avail_wind + avail_solar else 0
    result = {"Wind": avail_wind * fraction, "Solar": avail_solar * fraction,
              "Nuclear": nuclear, "Gas": 0.0, "Coal": 0.0}
    remaining = max(0.0, demand_mw - nuclear - renewable)
    marginal = 0.0 if renewable > 0 else (float(tech.loc["Nuclear", "variable_cost"]) if nuclear > 0 else np.nan)
    thermal = tech.loc[["Gas", "Coal"]].copy()
    thermal["marginal_cost"] = thermal.variable_cost + carbon_price * thermal.emissions_intensity
    for name, row in thermal.sort_values("marginal_cost", kind="stable").iterrows():
        amount = min(remaining, max(0.0, float(row.capacity_mw)))
        result[name] = amount
        if amount > 1e-9:
            marginal = float(row.marginal_cost)
        remaining = max(0.0, remaining - amount)
    shortage = remaining
    if shortage > 1e-7:
        marginal = np.nan  # no unsupported scarcity pricing assumption
    emissions = sum(result[name] * float(tech.loc[name, "emissions_intensity"]) for name in result)
    return {**result, "demand_mw": demand_mw, "cost_proxy_eur_mwh": marginal,
            "unserved_mw": shortage, "renewable_curtailment_mw": avail_wind + avail_solar - renewable,
            "emissions_t": emissions}


def simulate(hours=168, seed=42, carbon_price=80):
    p = profiles(hours, seed)
    return pd.DataFrame([dispatch(r.demand_mw, r.wind_factor, r.solar_factor, carbon_price)
                         for r in p.itertuples(index=False)])
