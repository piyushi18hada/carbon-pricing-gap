from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                 TableStyle, HRFlowable, Image)
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY

W, H = A4

NAVY  = colors.HexColor('#1a4a6b')
GREEN = colors.HexColor('#2e7d5e')
RED   = colors.HexColor('#a02020')
DARK  = colors.HexColor('#1f1f1f')
MID   = colors.HexColor('#555555')
LIGHT = colors.HexColor('#888888')
BG    = colors.HexColor('#f3f6f9')
RULE  = colors.HexColor('#ccd6e0')

OUT_DIR = Path(__file__).resolve().parent / 'outputs'
OUT_DIR.mkdir(parents=True, exist_ok=True)

doc = SimpleDocTemplate(
    str(OUT_DIR / 'policy_brief.pdf'),
    pagesize=A4,
    leftMargin=2.0*cm, rightMargin=2.0*cm,
    topMargin=1.8*cm, bottomMargin=1.8*cm,
)

HEAD   = ParagraphStyle('head', fontName='Helvetica-Bold', fontSize=15,
                         textColor=NAVY, leading=20, spaceAfter=3)
SUBH   = ParagraphStyle('subh', fontName='Helvetica', fontSize=10,
                         textColor=MID, leading=14, spaceAfter=10)
BODY   = ParagraphStyle('body', fontName='Helvetica', fontSize=9.5,
                         textColor=DARK, leading=14.5, spaceAfter=7, alignment=TA_JUSTIFY)
H2     = ParagraphStyle('h2', fontName='Helvetica-Bold', fontSize=10,
                         textColor=NAVY, leading=14, spaceBefore=10, spaceAfter=4)
BULLET = ParagraphStyle('bullet', fontName='Helvetica', fontSize=9.5,
                         textColor=DARK, leading=14, spaceAfter=4,
                         leftIndent=12, alignment=TA_JUSTIFY)
NOTE   = ParagraphStyle('note', fontName='Helvetica-Oblique', fontSize=8,
                         textColor=LIGHT, leading=12, spaceAfter=3)
STAT   = ParagraphStyle('stat', fontName='Helvetica-Bold', fontSize=13,
                         textColor=NAVY, leading=17, alignment=TA_CENTER, spaceAfter=2)
STAT_L = ParagraphStyle('statl', fontName='Helvetica', fontSize=8,
                         textColor=MID, leading=11, alignment=TA_CENTER, spaceAfter=4)

def rule(color=RULE):
    return HRFlowable(width="100%", thickness=0.7, color=color, spaceAfter=5, spaceBefore=2)

def bullet(txt):
    return Paragraph(f"\u2022  {txt}", BULLET)

def stat_box(number, label, color=NAVY):
    return Table([[Paragraph(number, ParagraphStyle('s',fontName='Helvetica-Bold',
                    fontSize=16, textColor=color, leading=19, alignment=TA_CENTER)),
                   Paragraph(label, ParagraphStyle('l', fontName='Helvetica', fontSize=8,
                    textColor=MID, leading=11, alignment=TA_CENTER))]],
                 colWidths=['100%'])

story = []

# ── HEADER ────────────────────────────────────────────────────────────────────
story.append(Paragraph(
    "Carbon Pricing and the Social Cost of Carbon:", HEAD))
story.append(Paragraph(
    "How Far Do U.S. States Fall Below the Federal Benchmark — and Who Bears the Cost?",
    ParagraphStyle('sh', fontName='Helvetica-Bold', fontSize=11.5,
                   textColor=DARK, leading=16, spaceAfter=4)))
story.append(Paragraph(
    "Piyushi Hada  \u00b7  Centre of Excellence in Public Policy, Law and Governance, IIT Kharagpur  \u00b7  June 2026",
    NOTE))
story.append(rule(NAVY))
story.append(Spacer(1, 4))

# ── KEY FINDINGS BOX ──────────────────────────────────────────────────────────
stats_data = [
    [Paragraph("$50.5/tCO\u2082", STAT), Paragraph("$17,368", STAT),
     Paragraph("3%", STAT), Paragraph("r = \u22120.57", STAT)],
    [Paragraph("Average gap across\nall 50 states, 2023", STAT_L),
     Paragraph("Income gap: priced\nvs unpriced states", STAT_L),
     Paragraph("Share of states pricing\ncarbon above 3% SCC benchmark", STAT_L),
     Paragraph("Correlation: gap\nvs median income (p<0.001)", STAT_L)],
]
st = Table(stats_data, colWidths=['25%','25%','25%','25%'])
st.setStyle(TableStyle([
    ('BACKGROUND', (0,0),(-1,-1), BG),
    ('LINEBELOW', (0,0),(-1,0), 0.5, RULE),
    ('LEFTPADDING', (0,0),(-1,-1), 6),
    ('RIGHTPADDING', (0,0),(-1,-1), 6),
    ('TOPPADDING', (0,0),(-1,0), 8),
    ('BOTTOMPADDING', (0,-1),(-1,-1), 8),
    ('TOPPADDING', (0,1),(-1,1), 4),
    ('BOTTOMPADDING', (0,0),(-1,0), 4),
    ('LINEBEFORE', (1,0),(3,-1), 0.5, RULE),
    ('VALIGN', (0,0),(-1,-1), 'MIDDLE'),
]))
story.append(st)
story.append(Spacer(1, 10))

# ── SECTION 1 ─────────────────────────────────────────────────────────────────
story.append(Paragraph("The Carbon Pricing Gap and Why It Matters", H2))
story.append(Paragraph(
    "The Social Cost of Carbon (SCC) is the U.S. government's official estimate of the economic "
    "harm caused by one additional tonne of CO\u2082 emissions. The Biden-era Interagency Working Group "
    "set the interim central value at $51/tCO\u2082 (2020 dollars, 3% discount rate), rising to an "
    "estimated $55/tCO\u2082 by 2023. The EPA's 2023 updated methodology places the central estimate "
    "at $190/tCO\u2082. When state-level carbon prices fall below the SCC, regulatory impact analyses "
    "undercount climate damages — leading to policy approvals that impose net social harm. "
    "This brief measures that gap across all 50 states for 2019-2023.", BODY))

# ── SECTION 2 ─────────────────────────────────────────────────────────────────
story.append(Paragraph("Findings: The Gap Is Large, Persistent, and Unequal", H2))
story.append(Paragraph(
    "Only 12 of 50 states had an explicit carbon price in 2023. California's "
    "cap-and-trade system produced the smallest gap ($19.53/tCO\u2082), followed by Washington "
    "state's new Cap-and-Invest programme ($4.00). The 11 RGGI states averaged a gap of "
    "$41.15/tCO\u2082 — priced, but still well below the SCC. The remaining 38 states bore the "
    "full $55/tCO\u2082 gap, meaning none of the climate damage from their emissions was priced "
    "into energy or production costs.", BODY))
story.append(Paragraph(
    "This gap did not narrow between 2019 and 2023. While RGGI prices rose from $5.26 to "
    "$13.85/tCO\u2082 and California prices rose from $17.16 to $35.47/tCO\u2082 — narrowing "
    "the gap in those states — no new state adopted explicit carbon pricing over this period "
    "(Washington only joined in 2023), leaving 38 states at a full gap throughout.", BODY))

# ── SECTION 3 ─────────────────────────────────────────────────────────────────
story.append(Paragraph("The Distributional Pattern: Lower-Income States Are Less Protected", H2))
story.append(Paragraph(
    "The gap is not distributed randomly across states. Cross-sectional analysis for 2023 reveals "
    "a strong negative correlation between state median household income and gap size "
    "(r = \u22120.57, p < 0.001): wealthier states are significantly more likely to have adopted "
    "explicit carbon pricing, resulting in a smaller gap. OLS regression (Model A, HC3 robust SE) "
    "finds that a $10,000 increase in median income is associated with a $3.45/tCO\u2082 reduction "
    "in gap size (p = 0.004, R\u00b2 = 0.41).", BODY))
story.append(Paragraph(
    "States without carbon pricing had an average poverty rate of 13.4%, compared to 10.4% for "
    "states with explicit carbon pricing. A positive bivariate correlation (r = 0.36, p = 0.011) "
    "confirms that higher-poverty states are less likely to have adopted pricing. When controlling "
    "for policy adoption in regression (Model C), poverty loses independent significance — "
    "indicating that income and poverty predict *whether* a state has adopted pricing, rather "
    "than the gap size conditional on adoption. The dominant explanatory variable in all models "
    "is a binary indicator for any carbon price, which reduces the gap by approximately $17-19/tCO\u2082 "
    "(p < 0.001).", BODY))

# ── SECTION 4 ─────────────────────────────────────────────────────────────────
story.append(Paragraph("Policy Implications", H2))
for b in [
    "Federal agencies should continue to apply the SCC in regulatory impact analyses for all states, "
    "not only those with explicit carbon prices. The gap documented here means that without SCC "
    "application, federal rules in unpriced states systematically undervalue climate co-benefits.",
    "A federal carbon price floor would eliminate the gap-through-policy-absence that disproportionately "
    "characterises lower-income states. Absent federal action, RGGI expansion to include Southern and "
    "Midwestern states would partially close the gap for the highest-poverty regions.",
    "State utility regulators in unpriced states should incorporate the SCC as a shadow price in "
    "electricity planning decisions — an approach consistently advocated by Policy Integrity in "
    "regulatory proceedings. This would internalise climate damages even without explicit carbon "
    "pricing legislation.",
    "The distributional pattern documented here reinforces the case for pairing any carbon pricing "
    "expansion with revenue recycling targeted at lower-income households, ensuring that the "
    "states that currently bear the largest unpriced carbon burden do not bear a regressive "
    "compliance cost when pricing is introduced.",
]:
    story.append(bullet(b))

story.append(Spacer(1, 6))
story.append(rule(RULE))

# ── LIMITATIONS + SOURCES ─────────────────────────────────────────────────────
story.append(Paragraph("Limitations", H2))
story.append(Paragraph(
    "This analysis uses explicit carbon prices only; implicit pricing through fuel excise taxes "
    "is omitted. Income and adoption are likely jointly determined by political economy factors "
    "not captured here. Cross-sectional regression cannot establish causality. The SCC benchmark "
    "of $55/tCO\u2082 is conservative: using EPA's 2023 estimate of $190/tCO\u2082 would increase "
    "all gap estimates by a factor of approximately 3.5.", BODY))

story.append(Paragraph("Data and Code", H2))
story.append(Paragraph(
    "Full dataset, analysis code, and figures available at: "
    "github.com/piyushihada/carbon-pricing-gap. "
    "Carbon price data: RGGI Inc. (rggi.org/auction-results); CARB (arb.ca.gov); "
    "WA Dept of Ecology. SCC: EPA/IWG TSD (2021). Income and poverty: Census ACS 2022. "
    "Emissions: EPA State GHG Inventories (2023); EIA Electric Power Annual (2022).", BODY))

story.append(rule(RULE))
story.append(Paragraph(
    "This policy brief is an independent research output. The analysis is not affiliated with "
    "or endorsed by the Institute for Policy Integrity or New York University.",
    NOTE))

doc.build(story)
print("Policy brief PDF generated.")
