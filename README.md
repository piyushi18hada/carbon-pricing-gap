# Carbon Pricing Gap Analysis: U.S. States vs the Social Cost of Carbon

**Author:** Piyushi Hada  
**Affiliation:** Centre of Excellence in Public Policy, Law and Governance, IIT Kharagpur  
**Contact:** piyushihada0018@gmail.com  
**Last updated:** June 2026

---

## Overview

This project examines the gap between effective carbon prices across all 50 U.S. states and the federal Social Cost of Carbon (SCC) — the benchmark developed by the EPA's Interagency Working Group (IWG) to represent the full economic damage of one tonne of CO₂ emissions.

**Core question:** How far below the SCC do state carbon prices fall, and does this gap correlate systematically with state income or poverty levels — suggesting distributional and environmental justice implications?

This analysis is directly motivated by the Institute for Policy Integrity's advocacy work on the SCC in federal regulatory impact analyses and its Environmental, Energy and Climate Justice programme, which focuses on distributional analysis of U.S. energy and environmental policy.

---

## Key Findings

| Finding | Value |
|---|---|
| States with explicit carbon price (2023) | 12 of 50 |
| Average gap across all 50 states (2023) | **$50.5 / tCO₂** |
| Gap in states with no carbon price (2023) | **$55.0 / tCO₂** (= full SCC) |
| Avg median income — unpriced states | $63,674 |
| Avg median income — priced states | $81,042 |
| Avg poverty rate — unpriced states | 13.4% |
| Avg poverty rate — priced states | 10.4% |
| Correlation: gap ↔ median income | r = −0.57 (p < 0.001) |
| Correlation: gap ↔ poverty rate | r = +0.36 (p = 0.011) |

**The carbon pricing gap is not random.** States that have adopted explicit carbon pricing are systematically wealthier and have lower poverty rates than those that have not. Unpriced carbon means regulatory cost-benefit analyses in those states undercount climate damages — a finding with direct implications for federal rulemaking and agency use of the SCC.

---

## Data Sources

All data is publicly available. No proprietary or paywalled sources are used.

| Dataset | Source | Variables |
|---|---|---|
| State carbon prices (explicit) | RGGI Inc. Auction Results (rggi.org); CARB Auction Notices (arb.ca.gov); WA Dept of Ecology | Annual avg clearing price, USD/tCO₂, 2019–2023 |
| Social Cost of Carbon | EPA/IWG Technical Support Document, Feb 2021 | SC-CO₂ at 3% discount rate, 2020 USD/tCO₂ |
| State CO₂ per capita | EPA State GHG Inventories (2023 edition) | tCO₂e per person, 2022 |
| Electricity emissions intensity | EIA Electric Power Annual (2022) | tCO₂ per MWh by state |
| Median household income | Census Bureau ACS 1-Year Estimates, 2022 | USD |
| Poverty rate | Census Bureau ACS 1-Year Estimates, 2022 | % below poverty line |

**Note on carbon price data:** Prices represent *explicit* carbon pricing only (cap-and-trade allowance prices and carbon taxes). Implicit carbon pricing via fuel excise taxes is excluded to maintain consistency with Policy Integrity's SCC framing, which focuses on whether agencies explicitly monetise carbon damages in regulatory impact analyses.

---

## Repository Structure

```
carbon-pricing-gap/
├── README.md
├── requirements.txt
├── data/
│   ├── carbon_gap_panel.csv       # Main panel dataset (50 states × 5 years)
│   └── data_sources.md            # Detailed source documentation
├── src/
│   ├── build_dataset.py           # Constructs dataset from documented values
│   └── analysis.py                # All figures, regressions, summary tables
├── outputs/
│   ├── figures/                   # All charts (PNG, 150 dpi)
│   │   ├── fig1_gap_timeseries.png
│   │   ├── fig2_gap_by_state_2023.png
│   │   ├── fig3_gap_vs_income.png
│   │   ├── fig4_gap_vs_poverty_ej.png
│   │   └── fig5_gap_by_region.png
│   ├── tables/
│   │   ├── regression_results.csv
│   │   ├── descriptive_by_region.csv
│   │   └── state_summary_2023.csv
│   └── policy_brief.pdf           # 2-page policy summary
└── notebooks/                     # (Coming) Jupyter versions of src scripts
```

---

## How to Reproduce

```bash
# Clone the repo
git clone https://github.com/piyushi18hada/carbon-pricing-gap
cd carbon-pricing-gap

# Install dependencies
pip install -r requirements.txt

# Build dataset
python src/build_dataset.py

# Run full analysis
python src/analysis.py
```

All outputs will be saved to `outputs/figures/` and `outputs/tables/`.

---

## Regression Summary

OLS regressions with HC3 robust standard errors (N = 50 states, cross-section 2023).

**Model A:** Gap ~ Median Income + Emissions Intensity  
→ R² = 0.41. A $10,000 increase in median income is associated with a **$3.45/tCO₂ smaller gap** (p = 0.004). Higher emissions intensity increases the gap (p = 0.004).

**Model B:** Gap ~ Income + Emissions Intensity + Carbon Price Dummy  
→ R² = 0.68. Having any carbon price reduces the gap by **$17.5/tCO₂** (p < 0.001). Income and intensity lose significance once policy is controlled for, suggesting income predicts *whether* a state adopts pricing, not gap size conditional on adoption.

**Model C:** Gap ~ Poverty Rate + Emissions Intensity + Carbon Price Dummy  
→ R² = 0.67. Poverty rate is not independently significant once policy adoption is controlled (p = 0.44), but the bivariate correlation (r = 0.36, p = 0.011) confirms lower-income, higher-poverty states are less likely to have adopted pricing.

**Interpretation:** The dominant driver of gap size is whether a state has adopted explicit carbon pricing. States that have not done so — which are disproportionately lower-income and higher-poverty — bear the full $55/tCO₂ SCC gap. This has environmental justice implications: climate damages are unpriced precisely in the states where populations are most economically vulnerable.

---

## Limitations

- **Income endogeneity:** Wealthier states may have adopted carbon pricing for reasons correlated with income but not caused by it (political economy, clean energy resources, urbanisation).
- **Implicit pricing omitted:** Fuel excise taxes create implicit carbon prices in all states. Including these would reduce gap estimates substantially but obscures the explicit policy signal relevant to SCC advocacy.
- **Cross-sectional regression:** The 2023 snapshot analysis cannot establish causality. Panel regressions with state fixed effects are planned.
- **SCC benchmark choice:** The $51–55/tCO₂ IWG interim value is used. The EPA's 2023 updated estimate of $190/tCO₂ would roughly quadruple all gap estimates.

---

## Citation

If you use this dataset or analysis, please cite:

> Hada, P. (2026). *Carbon Pricing Gap Analysis: U.S. States vs the Social Cost of Carbon.* GitHub repository. https://github.com/piyushi18hada/carbon-pricing-gap

---

## Related Work

- Dolphin, G., Merkle, M. (2024). Emissions-weighted Carbon Price: Sources and Methods. *Scientific Data.*
- Howard, P.H., Sylvan, D. (2015). *The Economic Climate: Establishing Expert Consensus on the Economics of Climate Change.* Institute for Policy Integrity.
- IWG (2021). *Technical Support Document: Social Cost of Carbon, Methane, and Nitrous Oxide.* U.S. Government.
- Institute for Policy Integrity (2023). *The Social Cost of Carbon.* Policy Integrity Publications.
