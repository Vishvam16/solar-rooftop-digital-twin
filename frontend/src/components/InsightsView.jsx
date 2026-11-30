import React from "react";

export default function InsightsView({ insights, notes, derived, isBaseline }) {
  return (
    <div>
      <section className="group">
        <h2>What the simulation shows</h2>
        <p className="lead">{isBaseline ? "These observations describe the baseline run." : "These observations compare your current run with the baseline run."} Each statement is calculated from the model output.</p>
        <ul className="insights">
          {insights.observations.map((t, i) => <li key={i}>{t}</li>)}
        </ul>
      </section>
      <section className="group">
        <h2>Assumptions to keep in mind</h2>
        <p className="lead">These points are not results of the model. They limit how far the results can be used.</p>
        <ul className="insights assumptions">
          {insights.assumptions.map((t, i) => <li key={i}>{t}</li>)}
        </ul>
      </section>
      <section className="group">
        <h2>About the model</h2>
        <ul className="insights assumptions">
          {notes.map((t, i) => <li key={i}>{t}</li>)}
        </ul>
        <details><summary>Derived quantities used in the charts</summary>
          <ul className="plain">{Object.entries(derived).map(([k, v]) => <li key={k}><strong>{k}</strong>: {v}</li>)}</ul>
        </details>
      </section>
    </div>
  );
}
