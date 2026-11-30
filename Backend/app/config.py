"""Policy-lever registry, output metadata and standard scenarios.

Every lever key MUST be the exact name of a constant in the Vensim .mdl file.
Baseline values are NOT stored here: they are parsed from the .mdl at start-up
(see mdl_parser.py), so the dashboard can never drift away from the model.
Only the slider range/step, labels and descriptions live here.

To add a lever: append a dict to LEVERS (see README, "Adding a policy parameter").
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MDL_PATH = ROOT / "Solar_Rooftop_Digital_Twin_Clean_Master.mdl"
CACHE_DIR = ROOT / ".cache"

LEVERS = [
    dict(key="s", label="Subsidy rate", unit="share of system cost", group="Primary policy levers",
         min=0.0, max=1.0, step=0.01, fmt="percent",
         help="Share of installation cost covered by the subsidy (limited by the subsidy cap). "
              "Raises household adoption attractiveness and increases subsidy spending."),
    dict(key="S max", label="Subsidy cap per installation", unit="Rs / household", group="Primary policy levers",
         min=0, max=300000, step=5000, fmt="rupees",
         help="Upper limit on the subsidy paid per installation. It only matters when subsidy rate x system cost exceeds it."),
    dict(key="CW", label="Awareness campaign spending", unit="Rs / month", group="Primary policy levers",
         min=0, max=2000000, step=10000, fmt="rupees",
         help="Monthly spending on public awareness campaigns. Raises awareness, which raises adoption attractiveness."),
    dict(key="CN", label="Installer workforce development spending", unit="Rs / month", group="Primary policy levers",
         min=0, max=2000000, step=10000, fmt="rupees",
         help="Monthly spending that trains new installer teams and so raises installation capacity."),
    dict(key="Annual Budget Allocation", label="Annual budget allocation", unit="Rs / year", group="Primary policy levers",
         min=0, max=300000000, step=1000000, fmt="rupees",
         help="Budget added to the government budget stock each year. In this model spending is not limited by the "
              "budget, so this changes the budget balance but not adoption."),
    dict(key="q N", label="Installations per team", unit="households / team / month", group="Implementation and infrastructure",
         min=1, max=6, step=0.1, fmt="number",
         help="Installation productivity of one installer team. Installation capacity = teams x productivity."),
    dict(key="tau B", label="Target backlog processing time", unit="months", group="Implementation and infrastructure",
         min=1, max=6, step=0.5, fmt="number",
         help="How quickly the installation backlog is worked down. The model comment requires at least 1 month."),
    dict(key="delta N", label="Workforce training conversion", unit="teams per Rs", group="Implementation and infrastructure",
         min=0.0, max=0.0001, step=0.000001, fmt="sci",
         help="Teams created per rupee of workforce spending. The same coefficient is also the team attrition rate in the model."),
    dict(key="alpha C", label="Campaign effectiveness", unit="per month", group="Implementation and infrastructure",
         min=0.0, max=0.2, step=0.005, fmt="number",
         help="How effectively campaign spending converts into awareness."),
]

# Illustrative policy bundles. These are policy ASSUMPTIONS, not model facts;
# the results shown for them come from actually running the model.
PRESETS = [
    dict(id="baseline", name="Baseline", description="Model defaults, no changes.", params={}),
    dict(id="high_subsidy", name="High subsidy",
         description="Subsidy rate raised from 30% to 60%.", params={"s": 0.6}),
    dict(id="infrastructure", name="Infrastructure expansion",
         description="Workforce spending tripled (Rs 4.5 lakh/month) and installer productivity raised to 4 per team.",
         params={"CN": 450000, "q N": 4}),
    dict(id="combined", name="Combined policy",
         description="Subsidy 45%, workforce spending Rs 3 lakh/month, campaign spending Rs 4 lakh/month.",
         params={"s": 0.45, "CN": 300000, "CW": 400000}),
]

# Exact Vensim names requested from every simulation.
SERIES_VARS = [
    "H", "B", "A", "K", "W", "N", "F", "E",
    "I", "I max", "P adopt", "Z",
    "D total", "G solar", "G self", "G export", "D import", "D net", "Avg Grid Power Import",
    "ES", "EW", "EN", "E total",
    "Adoption Percent", "Total Households",
]

# Sensitivity metrics: key -> (label, higher_is_better)
SENSITIVITY_METRICS = {
    "adoption_percent": ("Final rooftop solar adoption", True),
    "cumulative_spend": ("Cumulative government spending", False),
    "grid_dependence_pct": ("Grid dependence (import share of demand)", False),
    "peak_avg_grid_import_mw": ("Highest average grid import power", False),
    "backlog": ("Installation backlog at end", False),
    "cost_per_added_adopter": ("Subsidy cost per added adopter", False),
}

MODEL_NOTES = [
    "The Vensim model has no electricity reliability variable. The dashboard shows grid dependence "
    "(grid imports as a share of household demand) as a clearly labelled proxy.",
    "Peak load is only available as Avg Grid Power Import (monthly import energy / 730 hours). It is an average, not a true peak.",
    "Government spending is not limited by the budget stock F, so F can go negative. The dashboard reports this as a budget gap.",
    "The Z equation has no payback or waiting-time terms, although its comment describes them. The equation is followed as written.",
    "Default values are illustrative calibrations (see the comments in the .mdl), not measured data.",
]
