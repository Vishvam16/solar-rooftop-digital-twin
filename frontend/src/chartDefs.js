import { PALETTE } from "./components/Chart.jsx";

// Each chart plots variables that come from the Vensim model (or the derived ones listed by the API).
// scale only changes units for readability (e.g. kWh -> GWh).
export const CHARTS = [
  { id: "adoption", title: "Rooftop solar adoption", unit: "% of households", series: [{ key: "Adoption Percent", label: "Adoption" }] },
  { id: "adopters", title: "Households with rooftop solar", unit: "households", series: [{ key: "A", label: "Adopting households" }] },
  { id: "demand", title: "Grid electricity demand", unit: "GWh per month", series: [
    { key: "D total", label: "Household demand", scale: 1e-6 },
    { key: "G solar", label: "Solar generation", scale: 1e-6 },
    { key: "D import", label: "Grid import", scale: 1e-6 },
    { key: "D net", label: "Net grid demand", scale: 1e-6 }] },
  { id: "peak", title: "Peak-load pressure (average grid import power)", unit: "MW", series: [{ key: "Avg Grid Power Import", label: "Average grid import", scale: 1e-3 }],
    note: "The model has no true peak-load variable. This is monthly grid import energy divided by 730 hours." },
  { id: "dependence", title: "Supply reliability proxy: grid dependence", unit: "% of demand imported", series: [{ key: "Grid Dependence Percent", label: "Grid dependence" }],
    note: "The model has no reliability variable. Lower grid dependence means less exposure to grid supply shortfalls." },
  { id: "spend", title: "Monthly government spending", unit: "Rs lakh per month", series: [
    { key: "ES", label: "Subsidy", scale: 1e-5 }, { key: "EW", label: "Awareness campaign", scale: 1e-5 }, { key: "EN", label: "Workforce development", scale: 1e-5 }] },
  { id: "cumulative", title: "Cumulative government spending", unit: "Rs crore", series: [
    { key: "E", label: "Total", scale: 1e-7 }, { key: "Cumulative Subsidy Spend", label: "Subsidy", scale: 1e-7 },
    { key: "Cumulative Campaign Spend", label: "Campaign", scale: 1e-7 }, { key: "Cumulative Workforce Spend", label: "Workforce", scale: 1e-7 }] },
  { id: "budget", title: "Government budget balance", unit: "Rs crore", series: [{ key: "F", label: "Budget balance", scale: 1e-7 }],
    note: "Spending is not limited by the budget in the model, so the balance can go below zero." },
  { id: "capacity", title: "Installation capacity and completions", unit: "households per month", series: [
    { key: "I max", label: "Capacity" }, { key: "I", label: "Completed installations" }] },
  { id: "backlog", title: "Installation backlog", unit: "households", series: [{ key: "B", label: "Waiting for installation" }] },
  { id: "teams", title: "Installer teams", unit: "teams", series: [{ key: "N", label: "Teams" }] },
  { id: "awareness", title: "Public awareness", unit: "0 to 1", series: [{ key: "W", label: "Awareness" }] },
];

export const CHART_GROUPS = [
  { title: "Adoption", ids: ["adoption", "adopters", "awareness"] },
  { title: "Electricity demand and grid", ids: ["demand", "peak", "dependence"] },
  { title: "Government spending", ids: ["spend", "cumulative", "budget"] },
  { title: "Installation infrastructure", ids: ["capacity", "backlog", "teams"] },
];

export function rowsFor(chart, series) {
  return series.time.map((t, i) => {
    const row = { time: t };
    chart.series.forEach((s) => {
      const v = series[s.key][i];
      row[s.key] = v == null ? null : v * (s.scale || 1);
    });
    return row;
  });
}

export const linesFor = (chart) => chart.series.map((s, i) => ({ dataKey: s.key, name: s.label, color: PALETTE[i % PALETTE.length] }));

// Scenario comparison: one line per scenario for the first series of a chart.
export function compareRows(chart, scenarios) {
  const s0 = chart.series[0];
  const n = scenarios[0].series.time.length;
  return Array.from({ length: n }, (_, i) => {
    const row = { time: scenarios[0].series.time[i] };
    scenarios.forEach((sc) => {
      const v = sc.series[s0.key][i];
      row[sc.id] = v == null ? null : v * (s0.scale || 1);
    });
    return row;
  });
}
