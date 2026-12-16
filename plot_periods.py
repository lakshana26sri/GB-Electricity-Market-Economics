"""Compare observed MID and a simplified gas-stack proxy in four weeks."""
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

root = Path(__file__).resolve().parent
summary = pd.read_csv(root/'outputs/period_comparison.csv')
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10,
                     'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.titleweight': 'bold'})
fig, axes = plt.subplots(2, 2, figsize=(12.5, 8), sharey=True, layout='constrained')
fig.suptitle('Observed short-term prices and illustrative gas costs', fontsize=16, fontweight='bold', x=.02, ha='left')
for ax, row in zip(axes.flat, summary.itertuples()):
    frame = pd.read_csv(root/'outputs'/f'period_{row.start}_{row.end}.csv.gz')
    x = range(len(frame))
    ax.plot(x, frame.observed_mid_gbp_mwh, color='#203c55', lw=1.1, label='Observed APXMIDP')
    ax.plot(x, frame.model_price_gbp_mwh, color='#dc724d', lw=2, label='Modelled cost proxy')
    ax.set_title(f'{row.period} · {row.start} to {row.end}', loc='left', fontsize=10)
    ax.set_xticks([0,48,96,144,192,240,288], ['Day 1','2','3','4','5','6','7'])
    ax.grid(alpha=.16)
    ax.axhline(0, color='#aaa', lw=.6)
    ax.set_ylabel('£ / MWh')
axes[0,0].legend(frameon=False, fontsize=9, loc='upper left')
fig.text(.02, -.04, 'Elexon FUELHH and APXMIDP, 2026. Proxy uses fixed illustrative gas/carbon prices and fleet.\nAPXMIDP is a short-term market index; the proxy is not a forecast of it. Weeks were selected retrospectively.', fontsize=9, color='#52616c')
fig.savefig(root/'figures/historical_price_context.png', dpi=170, bbox_inches='tight', facecolor='white')

