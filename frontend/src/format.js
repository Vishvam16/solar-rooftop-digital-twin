const IN = "en-IN";

export const fmtNumber = (v, d = 1) => (v == null ? "n/a" : v.toLocaleString(IN, { maximumFractionDigits: d, minimumFractionDigits: 0 }));
export const fmtCrore = (rs) => (rs == null ? "n/a" : `Rs ${fmtNumber(rs / 1e7, Math.abs(rs) >= 1e9 ? 0 : 1)} crore`);
export const fmtRupees = (rs) => (rs == null ? "n/a" : `Rs ${Math.round(rs).toLocaleString(IN)}`);

// Format a lever value according to its "fmt" in the backend registry.
export function fmtLever(lever, v) {
  if (v == null || Number.isNaN(v)) return "";
  switch (lever.fmt) {
    case "percent": return `${Math.round(v * 100)}%`;
    case "rupees": return `Rs ${Math.round(v).toLocaleString(IN)}`;
    case "sci": return v.toExponential(1);
    default: return fmtNumber(v, 3);
  }
}

// KPI definitions shared by the overview cards, scenario table and sensitivity chart.
export const KPIS = [
  { key: "adoption_percent", label: "Rooftop solar adoption", fmt: (v) => `${fmtNumber(v, 1)}%`, unit: "% of households", higherIsBetter: true, delta: "pp" },
  { key: "adopters", label: "Households with solar", fmt: (v) => fmtNumber(v, 0), unit: "households", higherIsBetter: true },
  { key: "installed_capacity_mw", label: "Installed capacity", fmt: (v) => `${fmtNumber(v, 1)} MW`, unit: "MW", higherIsBetter: true },
  { key: "grid_dependence_pct", label: "Grid dependence (reliability proxy)", fmt: (v) => `${fmtNumber(v, 1)}%`, unit: "% of demand", higherIsBetter: false, delta: "pp" },
  { key: "peak_avg_grid_import_mw", label: "Highest average grid import", fmt: (v) => `${fmtNumber(v, 1)} MW`, unit: "MW", higherIsBetter: false },
  { key: "cumulative_spend", label: "Cumulative government spending", fmt: fmtCrore, unit: "Rs", higherIsBetter: false },
  { key: "cost_per_added_adopter", label: "Subsidy cost per added adopter", fmt: fmtRupees, unit: "Rs", higherIsBetter: false },
  { key: "max_budget_gap", label: "Largest budget gap", fmt: fmtCrore, unit: "Rs", higherIsBetter: false },
  { key: "backlog", label: "Installation backlog (month 120)", fmt: (v) => fmtNumber(v, 0), unit: "households", higherIsBetter: false },
  { key: "installer_teams", label: "Installer teams (month 120)", fmt: (v) => fmtNumber(v, 0), unit: "teams", higherIsBetter: true },
];

export const kpiByKey = Object.fromEntries(KPIS.map((k) => [k.key, k]));
