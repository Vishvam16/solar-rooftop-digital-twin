import React, { useState } from "react";
import { ResponsiveContainer, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ReferenceLine } from "recharts";
import { runSensitivity } from "../api.js";
import { fmtLever, fmtNumber, kpiByKey } from "../format.js";

export default function SensitivityView({ levers, changedParams }) {
  const [selected, setSelected] = useState(() => new Set(levers.map((l) => l.key)));
  const [delta, setDelta] = useState(20);
  const [metric, setMetric] = useState("adoption_percent");
  const [state, setState] = useState({ loading: false, error: null, data: null });

  const toggle = (k) => setSelected((s) => { const n = new Set(s); n.has(k) ? n.delete(k) : n.add(k); return n; });

  async function run() {
    setState({ loading: true, error: null, data: null });
    try {
      const data = await runSensitivity(changedParams, [...selected], delta);
      setState({ loading: false, error: null, data });
    } catch (e) {
      setState({ loading: false, error: e.message, data: null });
    }
  }

  const data = state.data;
  const def = kpiByKey[metric];
  let rows = [];
  if (data) {
    rows = data.rows
      .filter((r) => r.metrics[metric].swing != null)
      .map((r) => {
        const m = r.metrics[metric];
        return { key: r.key, name: r.label, lower: m.low - m.base, higher: m.high - m.base, swing: Math.abs(m.swing), low_value: r.low_value, high_value: r.high_value, lever: levers.find((l) => l.key === r.key) };
      })
      .sort((a, b) => b.swing - a.swing);
  }

  return (
    <div>
      <section className="group">
        <h2>Sensitivity analysis</h2>
        <p className="lead">Each selected parameter is lowered and raised on its own by the chosen percentage, starting from the current control-panel settings. The real model is re-run for every change.</p>
        <div className="row">
          <label>Change by <input className="text narrow" type="number" min="1" max="90" value={delta} onChange={(e) => setDelta(parseFloat(e.target.value) || 20)} /> %</label>
          <label>Objective <select value={metric} onChange={(e) => setMetric(e.target.value)}>
            {Object.entries(data ? data.metrics : { adoption_percent: { label: "Final rooftop solar adoption" }, cumulative_spend: { label: "Cumulative government spending" }, grid_dependence_pct: { label: "Grid dependence (import share of demand)" }, peak_avg_grid_import_mw: { label: "Highest average grid import power" }, backlog: { label: "Installation backlog at end" }, cost_per_added_adopter: { label: "Subsidy cost per added adopter" } })
              .map(([k, v]) => <option key={k} value={k}>{v.label}</option>)}
          </select></label>
          <button className="btn primary" onClick={run} disabled={state.loading || selected.size === 0}>{state.loading ? "Running model" : "Run sensitivity analysis"}</button>
        </div>
        <div className="checks">
          {levers.map((l) => (
            <label key={l.key}><input type="checkbox" checked={selected.has(l.key)} onChange={() => toggle(l.key)} /> {l.label}</label>
          ))}
        </div>
        {state.error && <p className="error-box" role="alert">{state.error}</p>}
      </section>

      {data && (
        <section className="group">
          <h2>Effect on: {data.metrics[metric].label}</h2>
          <p className="lead">Bars show how the result at month 120 changes (in {def.unit}) when each parameter is lowered or raised by {data.delta_pct}%. Longer bars mean greater influence.</p>
          <div style={{ width: "100%", height: Math.max(260, rows.length * 52 + 60) }}>
            <ResponsiveContainer>
              <BarChart data={rows} layout="vertical" margin={{ left: 24, right: 24, top: 8, bottom: 8 }}>
                <CartesianGrid stroke="#E3E9EF" horizontal={false} />
                <XAxis type="number" tick={{ fontSize: 12, fill: "#5A6B7B" }} tickFormatter={(v) => fmtNumber(v, 1)} />
                <YAxis type="category" dataKey="name" width={230} tick={{ fontSize: 12, fill: "#1B2A3A" }} />
                <Tooltip formatter={(v) => fmtNumber(v, 2)} />
                <Legend wrapperStyle={{ fontSize: 12 }} />
                <ReferenceLine x={0} stroke="#1B2A3A" />
                <Bar dataKey="lower" name="Parameter lowered" fill="#C98A1B" isAnimationActive={false} />
                <Bar dataKey="higher" name="Parameter raised" fill="#1F5FA8" isAnimationActive={false} />
              </BarChart>
            </ResponsiveContainer>
          </div>
          <div className="table-wrap">
            <table>
              <thead><tr><th>Parameter</th><th>Lowered to</th><th>Raised to</th><th>Result when lowered</th><th>Result when raised</th><th>Total swing</th></tr></thead>
              <tbody>
                {rows.map((r) => {
                  const src = data.rows.find((x) => x.key === r.key).metrics[metric];
                  return (
                    <tr key={r.key}>
                      <th scope="row">{r.name}</th>
                      <td>{fmtLever(r.lever, r.low_value)}</td><td>{fmtLever(r.lever, r.high_value)}</td>
                      <td>{def.fmt(src.low)}</td><td>{def.fmt(src.high)}</td><td>{fmtNumber(r.swing, 2)}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
          {rows.length > 0 && (
            <p className="callout">Largest influence on this objective: <strong>{rows[0].name}</strong>
              {rows.length > 1 && <>, followed by <strong>{rows[1].name}</strong></>}. Parameters whose swing is near zero have little effect on this objective in the model.</p>
          )}
        </section>
      )}
    </div>
  );
}
