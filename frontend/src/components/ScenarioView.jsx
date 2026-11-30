import React, { useState } from "react";
import Chart, { PALETTE } from "./Chart.jsx";
import { CHARTS, compareRows } from "../chartDefs.js";
import { KPIS, fmtNumber } from "../format.js";
import { exportScenarios } from "../csv.js";

function diff(def, cur, base) {
  if (cur == null || base == null) return "";
  const d = cur - base;
  if (Math.abs(d) < 1e-9 * Math.max(1, Math.abs(base))) return "";
  return `${d > 0 ? "+" : "-"}${def.delta === "pp" ? fmtNumber(Math.abs(d), 1) + " pp" : base !== 0 ? fmtNumber(Math.abs(d / base) * 100, 0) + "%" : fmtNumber(Math.abs(d), 1)}`;
}

export default function ScenarioView({ scenarios, ranking, running, onRunPresets, onSaveCurrent, onRemove, hasPresets }) {
  const [chartId, setChartId] = useState("adoption");
  const [name, setName] = useState("");
  const chart = CHARTS.find((c) => c.id === chartId);
  const base = scenarios.find((s) => s.id === "baseline") || scenarios[0];
  const colored = scenarios.map((s, i) => ({ ...s, color: PALETTE[i % PALETTE.length] }));

  return (
    <div>
      <section className="group">
        <h2>Scenarios</h2>
        <p className="lead">Scenarios are real model runs. Run the standard set, or save the most recent run under a name.</p>
        <div className="row">
          <button className="btn primary" onClick={onRunPresets} disabled={running}>{hasPresets ? "Re-run standard scenarios" : "Run standard scenarios"}</button>
          <input className="text" placeholder="Name for the last run" value={name} onChange={(e) => setName(e.target.value)} />
          <button className="btn" disabled={running || !name.trim()} onClick={() => { onSaveCurrent(name.trim()); setName(""); }}>Save last run as scenario</button>
          <button className="btn" disabled={!scenarios.length} onClick={() => exportScenarios(scenarios)}>Export comparison CSV</button>
        </div>
      </section>

      {scenarios.length === 0 ? (
        <p className="empty">No scenarios yet. Run the standard scenarios to compare baseline, high subsidy, infrastructure expansion and combined policy.</p>
      ) : (
        <>
          <section className="group">
            <div className="row between">
              <h2>Compare over time</h2>
              <select value={chartId} onChange={(e) => setChartId(e.target.value)} aria-label="Output to compare">
                {CHARTS.map((c) => <option key={c.id} value={c.id}>{c.title}</option>)}
              </select>
            </div>
            <Chart title={chart.title} unit={`${chart.unit}${chart.series.length > 1 ? " (" + chart.series[0].label + ")" : ""}`} note={chart.note} height={320}
                   rows={compareRows(chart, colored)} lines={colored.map((s) => ({ dataKey: s.id, name: s.name, color: s.color }))} />
          </section>

          <section className="group">
            <h2>Final results at month 120</h2>
            <div className="table-wrap">
              <table>
                <thead>
                  <tr><th>Measure</th>{colored.map((s) => (
                    <th key={s.id}><span className="dot" style={{ background: s.color }} />{s.name}
                      {!["baseline", "high_subsidy", "infrastructure", "combined"].includes(s.id) && <button className="link" onClick={() => onRemove(s.id)} aria-label={`Remove ${s.name}`}>Remove</button>}
                    </th>))}</tr>
                </thead>
                <tbody>
                  {KPIS.map((d) => (
                    <tr key={d.key}>
                      <th scope="row">{d.label}</th>
                      {colored.map((s) => (
                        <td key={s.id}>{d.fmt(s.kpis[d.key])}{s !== base && <small>{diff(d, s.kpis[d.key], base.kpis[d.key])}</small>}</td>
                      ))}
                    </tr>
                  ))}
                  <tr className="params-row"><th scope="row">Settings changed from baseline</th>
                    {colored.map((s) => <td key={s.id}>{Object.keys(s.params).length ? Object.entries(s.params).map(([k, v]) => `${k} = ${v}`).join(", ") : "none"}</td>)}</tr>
                </tbody>
              </table>
            </div>
          </section>

          {ranking && (
            <section className="group">
              <h2>Best scenario by objective</h2>
              <ul className="plain">
                {ranking.highest_adoption && <li>Highest adoption: <strong>{ranking.highest_adoption.name}</strong> ({fmtNumber(ranking.highest_adoption.value, 1)}%)</li>}
                {ranking.lowest_spend && <li>Lowest spending: <strong>{ranking.lowest_spend.name}</strong></li>}
                {ranking.lowest_grid_dependence && <li>Lowest grid dependence: <strong>{ranking.lowest_grid_dependence.name}</strong> ({fmtNumber(ranking.lowest_grid_dependence.value, 1)}%)</li>}
                {ranking.lowest_cost_per_added_adopter && <li>Lowest subsidy cost per added adopter: <strong>{ranking.lowest_cost_per_added_adopter.name}</strong></li>}
              </ul>
              <p className="chart-note">Rankings only compare the scenarios listed above. A scenario that wins on one objective may lose on another; see the table for the trade-offs.</p>
            </section>
          )}
        </>
      )}
    </div>
  );
}
