"""Regenerates the two grayscale charts used in the naive delta-neutral GM LP PDF report.

Reads the real backtest output already on disk (results_naive_delta_neutral_gm_lp/) and
produces two plain, monochrome PNG figures with labeled axes and units, matching the
standing documentation style (no color, no decoration). Rerun this script any time the
underlying backtest (paper_candidate_naive_delta_neutral_gm_lp.py) is rerun, to refresh
the figures from the current results.
"""
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime

RESULTS_DIR = r'D:\market-dynamics-research\applications\crypto_prop_trading\results_naive_delta_neutral_gm_lp'
OUT_DIR = RESULTS_DIR

plt.rcParams['font.family'] = 'Times New Roman'
plt.rcParams['axes.edgecolor'] = 'black'
plt.rcParams['axes.linewidth'] = 0.8
plt.rcParams['text.color'] = 'black'
plt.rcParams['axes.labelcolor'] = 'black'
plt.rcParams['xtick.color'] = 'black'
plt.rcParams['ytick.color'] = 'black'

with open(RESULTS_DIR + r'\equity_curve_daily_250k_typical.csv') as f:
    rows = list(csv.DictReader(f))
dates = [datetime.strptime(r['date'], '%Y-%m-%d') for r in rows]
equity = [float(r['equity']) for r in rows]

fig, ax = plt.subplots(figsize=(7.2, 3.4), dpi=200)
ax.plot(dates, equity, color='black', linewidth=1.2)
ax.set_title('Equity Curve, Naive Full-Delta-Neutral GM-Pool LP', fontsize=11, pad=10)
ax.set_xlabel('Date')
ax.set_ylabel('Portfolio Value (USD)')
ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
ax.xaxis.set_major_locator(mdates.MonthLocator(interval=6))
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, p: '${:,.0f}k'.format(v / 1000)))
ax.grid(True, color='0.85', linewidth=0.5)
for spine in ['top', 'right']:
    ax.spines[spine].set_visible(False)
fig.autofmt_xdate(rotation=0, ha='center')
fig.tight_layout()
fig.savefig(OUT_DIR + r'\report_equity_curve_grayscale.png', facecolor='white')
plt.close(fig)

with open(RESULTS_DIR + r'\quarterly_pnl_250k_typical.csv') as f:
    qrows = list(csv.DictReader(f))
periods = [r['period'] for r in qrows]
pnl = [float(r['pnl_usd']) for r in qrows]

fig2, ax2 = plt.subplots(figsize=(7.2, 3.0), dpi=200)
colors = ['0.35' if i < len(pnl) - 4 else '0.65' for i in range(len(pnl))]
bars = ax2.bar(periods, pnl, color=colors, edgecolor='black', linewidth=0.6)
ax2.set_title('Quarterly Profit and Loss, USD 250,000 Portfolio, Typical Costs', fontsize=11, pad=10)
ax2.set_xlabel('Calendar Quarter')
ax2.set_ylabel('Realized P&L (USD)')
ax2.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, p: '${:,.0f}k'.format(v / 1000)))
ax2.grid(True, axis='y', color='0.85', linewidth=0.5)
for spine in ['top', 'right']:
    ax2.spines[spine].set_visible(False)
plt.setp(ax2.get_xticklabels(), rotation=45, ha='right', fontsize=8)
fig2.tight_layout()
fig2.savefig(OUT_DIR + r'\report_quarterly_pnl_grayscale.png', facecolor='white')
plt.close(fig2)

print('Wrote report_equity_curve_grayscale.png and report_quarterly_pnl_grayscale.png to', OUT_DIR)
