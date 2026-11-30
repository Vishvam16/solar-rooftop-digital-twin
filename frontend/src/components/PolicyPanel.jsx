import React from "react";
import { fmtLever } from "../format.js";

function Lever({ lever, value, onChange, disabled }) {
  const changed = Math.abs(value - lever.baseline) > 1e-12;
  const invalid = Number.isNaN(value) || value < lever.min || value > lever.max;
  return (
    <div className={`lever ${changed ? "changed" : ""}`}>
      <div className="lever-head">
        <label htmlFor={`in-${lever.key}`}>{lever.label}</label>
        <span className="lever-value">{fmtLever(lever, value)}</span>
      </div>
      <input type="range" min={lever.min} max={lever.max} step={lever.step} value={Number.isNaN(value) ? lever.baseline : value}
             disabled={disabled} onChange={(e) => onChange(parseFloat(e.target.value))} aria-label={lever.label} />
      <div className="lever-inputs">
        <input id={`in-${lever.key}`} type="number" min={lever.min} max={lever.max} step={lever.step}
               value={Number.isNaN(value) ? "" : value} disabled={disabled}
               className={invalid ? "invalid" : ""} onChange={(e) => onChange(e.target.value === "" ? NaN : parseFloat(e.target.value))} />
        <span className="unit">{lever.unit}</span>
      </div>
      <div className="lever-meta">
        <span>Baseline {fmtLever(lever, lever.baseline)}</span>
        {changed && <span className="mod">Modified</span>}
      </div>
      {invalid && <p className="error-text">Enter a value from {fmtLever(lever, lever.min)} to {fmtLever(lever, lever.max)}.</p>}
      <details><summary>What this does</summary><p>{lever.help}</p></details>
    </div>
  );
}

export default function PolicyPanel({ levers, values, onChange, onRun, onReset, running, anyInvalid }) {
  const groups = [...new Set(levers.map((l) => l.group))];
  return (
    <aside className="panel" aria-label="Policy controls">
      <div className="panel-actions">
        <button className="btn primary" onClick={onRun} disabled={running || anyInvalid}>{running ? "Running simulation" : "Run simulation"}</button>
        <button className="btn" onClick={onReset} disabled={running}>Reset to baseline</button>
      </div>
      {groups.map((g) => (
        <fieldset key={g}>
          <legend>{g}</legend>
          {levers.filter((l) => l.group === g).map((l) => (
            <Lever key={l.key} lever={l} value={values[l.key]} disabled={running} onChange={(v) => onChange(l.key, v)} />
          ))}
        </fieldset>
      ))}
    </aside>
  );
}
