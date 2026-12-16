"""Plot historical-input cost proxy against observed MID, not forecast validation."""
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

root = Path(__file__).resolve().parent
summary = pd.read_csv(root/'outputs/historical_input_comparison.csv')
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,
                     'axes.spines.right':False,'axes.titleweight':'bold'})
fig, axes = plt.subplots(2,2,figsize=(12.5,8),sharey=True,layout='constrained')
fig.suptitle('Observed market index and historical-input gas costs',fontsize=16,fontweight='bold',x=.02,ha='left')
for ax,row in zip(axes.flat,summary.itertuples()):
    frame=pd.read_csv(root/'outputs'/f'historical_inputs_{row.start}_{row.end}.csv.gz')
    x=range(len(frame))
    ax.plot(x,frame.observed_mid_gbp_mwh,color='#203c55',lw=1.1,label='Observed APXMIDP')
    ax.plot(x,frame.model_price_gbp_mwh,color='#dc724d',lw=2,label='Historical-input cost proxy')
    ax.set_title(f'{row.period} · {row.start} to {row.end}',loc='left',fontsize=10)
    ax.set_xticks([0,48,96,144,192,240,288],['Day 1','2','3','4','5','6','7'])
    ax.grid(alpha=.16);ax.axhline(0,color='#aaa',lw=.6);ax.set_ylabel('£ / MWh')
axes[0,0].legend(frameon=False,fontsize=9,loc='upper left')
fig.text(.02,-.04,'Daily ONS gas SAP and monthly UKA futures averages are retrospective proxies, with £18/tCO₂ CPS.\nFleet assumptions remain illustrative. APXMIDP is a different product; this is not a price forecast or validation.',fontsize=9,color='#52616c')
fig.savefig(root/'figures/historical_input_costs.png',dpi=170,bbox_inches='tight',facecolor='white')
