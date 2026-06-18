"""
analysis.py
Full empirical analysis: descriptive stats, time trends, regression, EJ layer.
Produces all figures and tables for the GitHub repo.

Author: Piyushi Hada
"""

from pathlib import Path

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.ticker as mticker
import seaborn as sns
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

# ── Style ──────────────────────────────────────────────────────────────────────
plt.rcParams.update({
    'font.family':       'DejaVu Sans',
    'font.size':         10,
    'axes.spines.top':   False,
    'axes.spines.right': False,
    'axes.grid':         True,
    'grid.alpha':        0.3,
    'grid.linewidth':    0.6,
    'figure.dpi':        150,
})
NAVY   = '#1a4a6b'
GREEN  = '#2e7d5e'
ORANGE = '#c0632a'
GREY   = '#888888'
RED    = '#a02020'

ROOT = Path(__file__).resolve().parent.parent
FIG_DIR = ROOT / 'outputs' / 'figures'
TAB_DIR = ROOT / 'outputs' / 'tables'
FIG_DIR.mkdir(parents=True, exist_ok=True)
TAB_DIR.mkdir(parents=True, exist_ok=True)

# ── Load data ──────────────────────────────────────────────────────────────────
df = pd.read_csv(ROOT / 'data' / 'carbon_gap_panel.csv')
df23 = df[df['year'] == 2023].copy()

print("=== DESCRIPTIVE STATISTICS ===")
print(f"States with carbon price in 2023: {df23['has_carbon_price'].sum()}")
print(f"Average gap 2023 (all states):    ${df23['gap_usd_tco2'].mean():.1f}/tCO2")
print(f"Average gap 2023 (unpriced only): ${df23[df23['has_carbon_price']==0]['gap_usd_tco2'].mean():.1f}/tCO2")
print(f"SCC benchmark 2023: $55/tCO2 (IWG interim, 3% rate)")


# ══════════════════════════════════════════════════════════════════════════════
# FIGURE 1: Time series — average carbon pricing gap 2019–2023
# ══════════════════════════════════════════════════════════════════════════════
annual = df.groupby('year').agg(
    avg_gap=('gap_usd_tco2', 'mean'),
    avg_cp=('carbon_price_usd_tco2', 'mean'),
    scc=('scc_3pct_usd_tco2', 'first'),
    pct_priced=('has_carbon_price', 'mean'),
).reset_index()

fig, ax = plt.subplots(figsize=(8, 4.5))
ax.fill_between(annual['year'], annual['avg_gap'], alpha=0.12, color=RED)
ax.plot(annual['year'], annual['scc'], 'o--', color=NAVY, lw=2, ms=6,
        label='SCC (IWG interim, 3% rate)')
ax.plot(annual['year'], annual['avg_cp'], 's-', color=GREEN, lw=2, ms=6,
        label='Avg effective carbon price (50 states)')
ax.fill_between(annual['year'], annual['avg_cp'], annual['scc'],
                alpha=0.15, color=RED, label='Average gap')
ax.set_xlabel('Year')
ax.set_ylabel('USD / tonne CO₂')
ax.set_title('Figure 1. U.S. State Carbon Pricing Gap vs Social Cost of Carbon, 2019–2023',
             fontsize=11, fontweight='bold', loc='left')
ax.set_xticks([2019,2020,2021,2022,2023])
ax.legend(frameon=False, fontsize=9)
ax2 = ax.twinx()
ax2.bar(annual['year'], annual['pct_priced']*100, alpha=0.15, color=GREY, width=0.4)
ax2.set_ylabel('% of states with carbon price', color=GREY, fontsize=9)
ax2.tick_params(axis='y', labelcolor=GREY, labelsize=9)
ax2.spines['right'].set_visible(True)
ax2.set_ylim(0, 50)
ax.set_zorder(ax2.get_zorder()+1)
ax.patch.set_visible(False)
note = ('Source: RGGI Inc. auction results; CARB auction data; WA Dept of Ecology;\n'
        'EPA/IWG Technical Support Document (2021). SCC at 3% discount rate.')
fig.text(0.12, -0.04, note, fontsize=7.5, color=GREY, style='italic')
plt.tight_layout()
plt.savefig(f'{FIG_DIR}/fig1_gap_timeseries.png', bbox_inches='tight', dpi=150)
plt.close()
print("Fig 1 saved.")


# ══════════════════════════════════════════════════════════════════════════════
# FIGURE 2: Bar chart — 2023 gap by state (top 15 largest gap + all priced states)
# ══════════════════════════════════════════════════════════════════════════════
# Show top 20 worst gap + all priced states
top_gap = df23.nlargest(20, 'gap_usd_tco2')
priced  = df23[df23['has_carbon_price']==1].sort_values('gap_usd_tco2', ascending=False)
show = pd.concat([top_gap, priced]).drop_duplicates('state').sort_values('gap_usd_tco2')

colors_bar = [GREEN if r['has_carbon_price'] else RED for _, r in show.iterrows()]

fig, ax = plt.subplots(figsize=(9, 7))
bars = ax.barh(show['state'], show['gap_usd_tco2'], color=colors_bar, edgecolor='none', height=0.7)
ax.axvline(0, color='black', lw=0.8)
ax.set_xlabel('Gap = SCC − Effective Carbon Price (USD / tonne CO₂)')
ax.set_title('Figure 2. Carbon Pricing Gap by State, 2023\n'
             '(Top 20 highest-gap states + all states with explicit carbon price)',
             fontsize=11, fontweight='bold', loc='left')
# Annotate price for priced states
for _, row in show[show['has_carbon_price']==1].iterrows():
    idx = show[show['state']==row['state']].index[0]
    ax.text(row['gap_usd_tco2'] + 0.5, list(show['state']).index(row['state']),
            f"${row['carbon_price_usd_tco2']:.0f}/t", va='center', fontsize=8, color=GREEN)
patch_red   = mpatches.Patch(color=RED,   label='No explicit carbon price (gap = SCC)')
patch_green = mpatches.Patch(color=GREEN, label='Has carbon price (gap = SCC − price)')
ax.legend(handles=[patch_red, patch_green], frameon=False, fontsize=9)
note = 'Source: RGGI Inc.; CARB; EPA/IWG (2021). SCC = $55/tCO₂ (3% rate, 2023).'
fig.text(0.12, -0.02, note, fontsize=7.5, color=GREY, style='italic')
plt.tight_layout()
plt.savefig(f'{FIG_DIR}/fig2_gap_by_state_2023.png', bbox_inches='tight', dpi=150)
plt.close()
print("Fig 2 saved.")


# ══════════════════════════════════════════════════════════════════════════════
# FIGURE 3: Scatter — Gap vs Median Income (2023) with regression line
# ══════════════════════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(8, 5.5))
region_colors = {'Northeast': NAVY, 'Midwest': ORANGE, 'South': RED, 'West': GREEN}
for region, grp in df23.groupby('region'):
    ax.scatter(grp['median_income_usd']/1000, grp['gap_usd_tco2'],
               c=region_colors[region], label=region, s=50, alpha=0.8, edgecolors='white', lw=0.4)
# Regression line
x = df23['median_income_usd']/1000
y = df23['gap_usd_tco2']
slope, intercept, r, p, se = stats.linregress(x, y)
xfit = np.linspace(x.min(), x.max(), 100)
ax.plot(xfit, intercept + slope*xfit, color='black', lw=1.5, ls='--', alpha=0.6,
        label=f'OLS fit (r={r:.2f}, p={p:.3f})')
# Annotate outliers
for _, row in df23.iterrows():
    if row['abbr'] in ['WY','ND','WV','CA','NJ','WA','MS']:
        ax.annotate(row['abbr'], (row['median_income_usd']/1000, row['gap_usd_tco2']),
                    textcoords='offset points', xytext=(4,2), fontsize=7.5, color='#333333')
ax.set_xlabel('Median Household Income (USD thousands, ACS 2022)', fontsize=10)
ax.set_ylabel('Carbon Pricing Gap (USD / tonne CO₂, 2023)', fontsize=10)
ax.set_title('Figure 3. Carbon Pricing Gap vs. State Median Income, 2023',
             fontsize=11, fontweight='bold', loc='left')
ax.legend(frameon=False, fontsize=9, ncol=2)
note = 'Source: RGGI Inc.; CARB; EPA/IWG (2021); Census Bureau ACS 2022.\nNote: 38 states with no carbon price have gap = SCC ($55).'
fig.text(0.12, -0.04, note, fontsize=7.5, color=GREY, style='italic')
plt.tight_layout()
plt.savefig(f'{FIG_DIR}/fig3_gap_vs_income.png', bbox_inches='tight', dpi=150)
plt.close()
print(f"Fig 3 saved. Corr: r={r:.3f}, p={p:.3f}, slope={slope:.3f}")


# ══════════════════════════════════════════════════════════════════════════════
# FIGURE 4: Scatter — Gap vs Poverty Rate (EJ layer)
# bubble size = CO2 per capita, color = RGGI membership
# ══════════════════════════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(8.5, 5.5))
for _, row in df23.iterrows():
    color = NAVY if row['rggi_member'] else (GREEN if row['ca_wci'] or row['wa_cap_invest'] else RED)
    size  = max(20, row['co2_per_capita'] * 2.5)
    ax.scatter(row['poverty_rate_pct'], row['gap_usd_tco2'],
               s=size, color=color, alpha=0.65, edgecolors='white', lw=0.5)
# OLS
xp = df23['poverty_rate_pct']
yp = df23['gap_usd_tco2']
slope2, int2, r2, p2, _ = stats.linregress(xp, yp)
xfit2 = np.linspace(xp.min(), xp.max(), 100)
ax.plot(xfit2, int2 + slope2*xfit2, color='black', lw=1.5, ls='--', alpha=0.6,
        label=f'OLS fit (r={r2:.2f}, p={p2:.3f})')
# Annotate key states
for _, row in df23.iterrows():
    if row['abbr'] in ['MS','LA','WV','NM','NH','NJ','CA','WA','WY']:
        ax.annotate(row['abbr'], (row['poverty_rate_pct'], row['gap_usd_tco2']),
                    textcoords='offset points', xytext=(4,2), fontsize=7.5)
p_rggi = mpatches.Patch(color=NAVY,  label='RGGI member')
p_wci  = mpatches.Patch(color=GREEN, label='CA/WA pricing')
p_none = mpatches.Patch(color=RED,   label='No carbon price')
ax.legend(handles=[p_rggi, p_wci, p_none], frameon=False, fontsize=9)
ax.set_xlabel('Poverty Rate (%, ACS 2022)', fontsize=10)
ax.set_ylabel('Carbon Pricing Gap (USD / tonne CO₂, 2023)', fontsize=10)
ax.set_title('Figure 4. Carbon Pricing Gap vs. Poverty Rate, 2023\n'
             '(Bubble size = CO₂ per capita; color = pricing regime)',
             fontsize=11, fontweight='bold', loc='left')
note = 'Source: RGGI Inc.; CARB; EPA/IWG (2021); Census ACS 2022; EPA State GHG Inventories.'
fig.text(0.12, -0.03, note, fontsize=7.5, color=GREY, style='italic')
plt.tight_layout()
plt.savefig(f'{FIG_DIR}/fig4_gap_vs_poverty_ej.png', bbox_inches='tight', dpi=150)
plt.close()
print(f"Fig 4 saved. Poverty corr: r={r2:.3f}, p={p2:.3f}")


# ══════════════════════════════════════════════════════════════════════════════
# FIGURE 5: Regional boxplot — gap distribution by region
# ══════════════════════════════════════════════════════════════════════════════
region_order = ['Northeast', 'Midwest', 'South', 'West']
fig, ax = plt.subplots(figsize=(8, 4.5))
data_by_region = [df23[df23['region']==r]['gap_usd_tco2'].values for r in region_order]
bp = ax.boxplot(data_by_region, tick_labels=region_order, patch_artist=True,
                medianprops=dict(color='white', lw=2),
                whiskerprops=dict(color='#555555'),
                capprops=dict(color='#555555'),
                flierprops=dict(marker='o', color='#888888', ms=5))
region_pal = [NAVY, ORANGE, RED, GREEN]
for patch, color in zip(bp['boxes'], region_pal):
    patch.set_facecolor(color)
    patch.set_alpha(0.75)
ax.set_ylabel('Carbon Pricing Gap (USD / tonne CO₂, 2023)')
ax.set_title('Figure 5. Distribution of Carbon Pricing Gap by U.S. Census Region, 2023',
             fontsize=11, fontweight='bold', loc='left')
note = 'Source: RGGI Inc.; CARB; EPA/IWG (2021).'
fig.text(0.12, -0.02, note, fontsize=7.5, color=GREY, style='italic')
plt.tight_layout()
plt.savefig(f'{FIG_DIR}/fig5_gap_by_region.png', bbox_inches='tight', dpi=150)
plt.close()
print("Fig 5 saved.")


# ══════════════════════════════════════════════════════════════════════════════
# OLS REGRESSION ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════
print("\n=== REGRESSION ANALYSIS ===")

# Normalise income to $10k units for interpretable coefficients
df23_r = df23.copy()
df23_r['income_10k'] = df23_r['median_income_usd'] / 10000

# Model A: Gap ~ income + emissions intensity
modA = smf.ols('gap_usd_tco2 ~ income_10k + emissions_intensity_tco2_mwh', data=df23_r).fit(
    cov_type='HC3')

# Model B: Gap ~ income + emissions intensity + RGGI + CA_WCI/WA
df23_r['any_price'] = df23_r[['rggi_member','ca_wci','wa_cap_invest']].max(axis=1)
modB = smf.ols('gap_usd_tco2 ~ income_10k + emissions_intensity_tco2_mwh + any_price',
               data=df23_r).fit(cov_type='HC3')

# Model C: Poverty + emissions intensity
modC = smf.ols('gap_usd_tco2 ~ poverty_rate_pct + emissions_intensity_tco2_mwh + any_price',
               data=df23_r).fit(cov_type='HC3')

for name, mod in [('Model A (Income)', modA), ('Model B (Income + Policy)', modB),
                   ('Model C (Poverty + Policy)', modC)]:
    print(f"\n{name}")
    print(f"  R-squared: {mod.rsquared:.3f} | Adj R²: {mod.rsquared_adj:.3f}")
    print(f"  N = {int(mod.nobs)}")
    for coef, val, pval, se in zip(mod.params.index, mod.params,
                                    mod.pvalues, mod.bse):
        stars = '***' if pval<0.01 else '**' if pval<0.05 else '*' if pval<0.1 else ''
        print(f"  {coef:40s}: {val:8.3f}  (SE={se:.3f}, p={pval:.3f}) {stars}")

# Save regression table
summary_rows = []
for name, mod in [('Model A', modA), ('Model B', modB), ('Model C', modC)]:
    for coef, val, pval, se in zip(mod.params.index, mod.params, mod.pvalues, mod.bse):
        summary_rows.append({'model': name, 'variable': coef, 'coef': round(val,3),
                              'se_hc3': round(se,3), 'p_value': round(pval,3),
                              'r_squared': round(mod.rsquared,3)})
reg_df = pd.DataFrame(summary_rows)
reg_df.to_csv(f'{TAB_DIR}/regression_results.csv', index=False)

# Descriptive summary table
desc = df23.groupby('region').agg(
    n_states=('state','count'),
    avg_gap=('gap_usd_tco2','mean'),
    avg_income=('median_income_usd','mean'),
    avg_poverty=('poverty_rate_pct','mean'),
    avg_emissions_intensity=('emissions_intensity_tco2_mwh','mean'),
    pct_priced=('has_carbon_price','mean'),
).round(2)
desc.to_csv(f'{TAB_DIR}/descriptive_by_region.csv')

# Full 2023 summary
df23[['state','abbr','region','carbon_price_usd_tco2','gap_usd_tco2','gap_pct_scc',
      'median_income_usd','poverty_rate_pct','emissions_intensity_tco2_mwh',
      'co2_per_capita']].to_csv(f'{TAB_DIR}/state_summary_2023.csv', index=False)

print("\n=== KEY FINDINGS ===")
avg_gap = df23['gap_usd_tco2'].mean()
unpriced_pov = df23[df23['has_carbon_price']==0]['poverty_rate_pct'].mean()
priced_pov   = df23[df23['has_carbon_price']==1]['poverty_rate_pct'].mean()
unpriced_inc = df23[df23['has_carbon_price']==0]['median_income_usd'].mean()
priced_inc   = df23[df23['has_carbon_price']==1]['median_income_usd'].mean()
print(f"  Average gap across all 50 states (2023):   ${avg_gap:.1f}/tCO2")
print(f"  Gap for unpriced states (2023):             $55.0/tCO2 (= full SCC)")
print(f"  Avg poverty rate — no carbon price states:  {unpriced_pov:.1f}%")
print(f"  Avg poverty rate — carbon priced states:    {priced_pov:.1f}%")
print(f"  Avg median income — no carbon price states: ${unpriced_inc:,.0f}")
print(f"  Avg median income — carbon priced states:   ${priced_inc:,.0f}")
print(f"\nAll outputs saved to outputs/ directory.")
