// CSV export of actual simulation output (no values are generated here).
function toCsv(rows) {
  return rows.map((r) => r.map((c) => {
    const s = c == null ? "" : String(c);
    return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
  }).join(",")).join("\n");
}

function download(name, text) {
  const url = URL.createObjectURL(new Blob([text], { type: "text/csv;charset=utf-8" }));
  const a = document.createElement("a");
  a.href = url; a.download = name; a.click();
  URL.revokeObjectURL(url);
}

export function exportRun(result, name = "simulation") {
  const cols = Object.keys(result.series).filter((k) => k !== "time");
  const rows = [["Month", ...cols]];
  result.series.time.forEach((t, i) => rows.push([t, ...cols.map((c) => result.series[c][i])]));
  download(`${name}.csv`, toCsv(rows));
}

export function exportScenarios(scenarios) {
  if (!scenarios.length) return;
  const cols = Object.keys(scenarios[0].series).filter((k) => k !== "time");
  const rows = [["Scenario", "Month", ...cols]];
  scenarios.forEach((s) => s.series.time.forEach((t, i) => rows.push([s.name, t, ...cols.map((c) => s.series[c][i])])));
  download("scenario_comparison.csv", toCsv(rows));
}
