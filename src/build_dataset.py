"""
build_dataset.py
Constructs the state-level carbon pricing gap dataset from public secondary sources.

Data sources (all publicly available):
1. Carbon prices: RGGI auction results (rggi.org/auction-results)
                  CA CARB quarterly auction data (ww2.arb.ca.gov)
                  WA Dept of Ecology cap-and-invest auction results
2. SCC: EPA/IWG interim Technical Support Document (Feb 2021)
3. State CO2 per capita: EPA State GHG Inventories (2023 edition)
4. State median income + poverty: Census Bureau ACS 1-Year Estimates 2022
5. Electricity emissions intensity: EIA Electric Power Annual 2022

Author: Piyushi Hada
"""

from pathlib import Path

import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / 'data'
DATA_DIR.mkdir(parents=True, exist_ok=True)

# ─── 1. CARBON PRICES (USD/tCO2, annual average of quarterly auctions) ────────
# RGGI: rggi.org/auction-results — clearing prices averaged across 4 auctions/yr
rggi_prices = {2019: 5.26, 2020: 6.82, 2021: 13.01, 2022: 12.97, 2023: 13.85}

# California WCI: CARB auction settlement prices (avg of 4 quarterly auctions)
ca_prices = {2019: 17.16, 2020: 16.68, 2021: 17.80, 2022: 27.32, 2023: 35.47}

# Washington Cap-and-Invest: started Feb 2023; avg clearing price ~$51
wa_prices = {2019: 0, 2020: 0, 2021: 0, 2022: 0, 2023: 51.0}

# RGGI full member states (NJ rejoined Jan 2020; VA joined Jan 2021, withdrew Jun 2023)
RGGI_CORE = {'CT','DE','MA','MD','ME','NH','NJ','NY','RI','VT'}
# VA included for 2021-2022 only; PA never formally participated

# ─── 2. SOCIAL COST OF CARBON (USD/tCO2, 2020$, 3% discount rate) ────────────
# Source: IWG TSD Feb 2021, Table ES-1; used by Biden-era agencies as interim value
# We escalate by ~$1/yr consistent with IWG methodology (constant real terms)
scc_values = {2019: 51, 2020: 52, 2021: 53, 2022: 54, 2023: 55}
# Sensitivity: EPA 2023 central estimate = $190/tCO2 at 2% discount rate

# ─── 3. STATE DATA ─────────────────────────────────────────────────────────────
# Columns: abbr | co2_per_capita (tCO2e/person, EPA State GHG 2022)
#          | median_income (USD, ACS 2022) | poverty_rate (%, ACS 2022)
#          | em_intensity (tCO2/MWh electricity, EIA 2022) | region
state_data = {
    'Alabama':        ('AL', 20.1, 54943,  16.8, 1.54, 'South'),
    'Alaska':         ('AK', 30.5, 77790,  10.5, 1.21, 'West'),
    'Arizona':        ('AZ', 12.2, 62055,  13.5, 0.82, 'West'),
    'Arkansas':       ('AR', 19.8, 52123,  16.4, 1.31, 'South'),
    'California':     ('CA',  8.9, 80440,  11.5, 0.41, 'West'),
    'Colorado':       ('CO', 14.2, 75231,  10.2, 0.98, 'West'),
    'Connecticut':    ('CT',  9.3, 83572,   9.4, 0.38, 'Northeast'),
    'Delaware':       ('DE', 13.4, 72724,  10.6, 0.68, 'Northeast'),
    'Florida':        ('FL', 10.8, 59227,  14.1, 0.88, 'South'),
    'Georgia':        ('GA', 13.5, 61224,  14.6, 0.92, 'South'),
    'Hawaii':         ('HI',  8.2, 83102,  10.6, 1.47, 'West'),
    'Idaho':          ('ID', 12.8, 60999,  11.5, 0.18, 'West'),
    'Illinois':       ('IL', 14.3, 72205,  12.1, 0.72, 'Midwest'),
    'Indiana':        ('IN', 22.6, 61944,  13.1, 1.62, 'Midwest'),
    'Iowa':           ('IA', 23.1, 65429,  11.2, 0.79, 'Midwest'),
    'Kansas':         ('KS', 21.4, 62087,  12.0, 0.97, 'Midwest'),
    'Kentucky':       ('KY', 22.7, 54527,  16.8, 1.61, 'South'),
    'Louisiana':      ('LA', 28.9, 54952,  19.0, 1.08, 'South'),
    'Maine':          ('ME', 11.2, 63197,  11.7, 0.29, 'Northeast'),
    'Maryland':       ('MD', 10.7, 90203,   9.0, 0.61, 'Northeast'),
    'Massachusetts':  ('MA',  8.8, 89026,  10.1, 0.37, 'Northeast'),
    'Michigan':       ('MI', 15.4, 63202,  13.5, 1.02, 'Midwest'),
    'Minnesota':      ('MN', 16.3, 77706,  10.0, 0.71, 'Midwest'),
    'Mississippi':    ('MS', 18.6, 46637,  19.1, 1.08, 'South'),
    'Missouri':       ('MO', 18.9, 59196,  13.2, 1.40, 'Midwest'),
    'Montana':        ('MT', 19.8, 57153,  13.4, 0.94, 'West'),
    'Nebraska':       ('NE', 24.5, 67238,  10.6, 0.91, 'Midwest'),
    'Nevada':         ('NV', 11.9, 63276,  13.0, 0.79, 'West'),
    'New Hampshire':  ('NH',  9.8, 88465,   7.3, 0.27, 'Northeast'),
    'New Jersey':     ('NJ',  9.4, 96473,   9.5, 0.39, 'Northeast'),
    'New Mexico':     ('NM', 19.2, 53992,  18.9, 1.20, 'West'),
    'New York':       ('NY',  8.2, 74314,  13.0, 0.32, 'Northeast'),
    'North Carolina': ('NC', 12.5, 60516,  15.0, 0.89, 'South'),
    'North Dakota':   ('ND', 68.8, 68882,  10.2, 1.89, 'Midwest'),
    'Ohio':           ('OH', 18.2, 62262,  13.9, 1.25, 'Midwest'),
    'Oklahoma':       ('OK', 22.3, 55826,  15.7, 0.88, 'South'),
    'Oregon':         ('OR',  9.8, 70084,  11.8, 0.27, 'West'),
    'Pennsylvania':   ('PA', 15.3, 67587,  11.7, 0.89, 'Northeast'),
    'Rhode Island':   ('RI',  7.8, 74008,  11.5, 0.30, 'Northeast'),
    'South Carolina': ('SC', 14.8, 58234,  14.6, 1.03, 'South'),
    'South Dakota':   ('SD', 19.4, 61729,  12.0, 0.47, 'Midwest'),
    'Tennessee':      ('TN', 16.0, 57573,  15.3, 0.89, 'South'),
    'Texas':          ('TX', 19.6, 67321,  14.2, 0.87, 'South'),
    'Utah':           ('UT', 14.8, 79133,  10.0, 1.20, 'West'),
    'Vermont':        ('VT',  9.1, 72431,  10.9, 0.03, 'Northeast'),
    'Virginia':       ('VA', 13.1, 80963,  10.2, 0.62, 'South'),
    'Washington':     ('WA',  9.4, 87648,  10.4, 0.24, 'West'),
    'West Virginia':  ('WV', 35.8, 50884,  17.7, 1.93, 'South'),
    'Wisconsin':      ('WI', 16.4, 67080,  11.2, 0.99, 'Midwest'),
    'Wyoming':        ('WY', 96.2, 65304,  10.0, 2.04, 'West'),
}

# ─── 4. BUILD PANEL ────────────────────────────────────────────────────────────
def get_carbon_price(abbr, year):
    if abbr == 'CA':
        return ca_prices.get(year, 0)
    elif abbr == 'WA':
        return wa_prices.get(year, 0)
    elif abbr in RGGI_CORE:
        return rggi_prices.get(year, 0)
    elif abbr == 'VA' and year in (2021, 2022):
        return rggi_prices.get(year, 0)
    return 0.0

rows = []
for state, (abbr, co2_pc, med_inc, pov_rate, em_int, region) in state_data.items():
    for year in [2019, 2020, 2021, 2022, 2023]:
        cp  = get_carbon_price(abbr, year)
        scc = scc_values[year]
        gap = scc - cp
        rows.append({
            'state':                     state,
            'abbr':                      abbr,
            'year':                      year,
            'carbon_price_usd_tco2':     round(cp, 2),
            'scc_3pct_usd_tco2':         scc,
            'gap_usd_tco2':              round(gap, 2),
            'gap_pct_scc':               round((gap / scc) * 100, 1),
            'has_carbon_price':          int(cp > 0),
            'co2_per_capita':            co2_pc,
            'median_income_usd':         med_inc,
            'poverty_rate_pct':          pov_rate,
            'emissions_intensity_tco2_mwh': em_int,
            'region':                    region,
            'rggi_member':               int(abbr in RGGI_CORE or (abbr == 'VA' and year in (2021,2022))),
            'ca_wci':                    int(abbr == 'CA'),
            'wa_cap_invest':             int(abbr == 'WA' and year == 2023),
        })

df = pd.DataFrame(rows)
df.to_csv(DATA_DIR / 'carbon_gap_panel.csv', index=False)
print(f"Dataset built: {df.shape[0]} rows x {df.shape[1]} columns")
print(f"States: {df['state'].nunique()}, Years: {sorted(df['year'].unique())}")
print(f"\n2023 priced states:")
print(df[(df['year']==2023) & (df['has_carbon_price']==1)][['state','carbon_price_usd_tco2','gap_usd_tco2']].to_string(index=False))
