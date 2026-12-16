"""Plot the saved scenario output. Run analysis.py first."""
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

root = Path(__file__).resolve().parent
df = pd.read_csv(root / 'outputs/scenario_comparison.csv')
labels = ['Base', 'Gas price\n+30%', 'Carbon price\n+30%', 'Wind output\n−20%', 'Supply proxy\n+30% stress']
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10, 'axes.spines.top': False,
                     'axes.spines.right': False, 'axes.titleweight': 'bold'})
fig, ax = plt.subplots(1, 2, figsize=(11.5, 5.2), layout='constrained')
fig.suptitle('How assumptions change a modelled GB gas stack', fontsize=16, fontweight='bold', x=.02, ha='left')
colors = ['#203c55', '#268981', '#268981', '#e7a84b', '#c8604e']
for axis, col, title, unit in [(ax[0], 'average_model_price_gbp_mwh', 'Marginal-cost proxy', '£/MWh'),
                                (ax[1], 'gas_emissions_ktco2', 'Gas generation emissions', 'ktCO₂')]:
    values = df[col].to_numpy()
    bars = axis.barh(labels[::-1], values[::-1], color=colors[::-1], height=.62)
    axis.set_title(title, loc='left', pad=12)
    axis.set_xlabel(unit)
    axis.grid(axis='x', alpha=.16)
    axis.set_axisbelow(True)
    axis.set_xlim(0, max(values)*1.23)
    axis.bar_label(bars, labels=[f'{v:,.1f}' for v in values[::-1]], padding=5, fontsize=9)
fig.text(.02, -.03, 'Real Elexon generation, 1–7 Sep 2026; illustrative costs and counterfactual assumptions.\nProxy is not an observed electricity price. The +30% supply-proxy case is an extreme stress.', fontsize=9, color='#52616c')
(root / 'figures').mkdir(exist_ok=True)
fig.savefig(root / 'figures/scenario_comparison.png', dpi=180, bbox_inches='tight', facecolor='white')
