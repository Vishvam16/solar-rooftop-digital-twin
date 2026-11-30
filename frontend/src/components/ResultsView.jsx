import React from "react";
import Chart from "./Chart.jsx";
import { CHARTS, CHART_GROUPS, rowsFor, linesFor } from "../chartDefs.js";

export default function ResultsView({ result }) {
  const byId = Object.fromEntries(CHARTS.map((c) => [c.id, c]));
  return (
    <div>
      {CHART_GROUPS.map((g) => (
        <section key={g.title} className="group">
          <h2>{g.title}</h2>
          <div className="chart-grid">
            {g.ids.map((id) => {
              const c = byId[id];
              return <Chart key={id} title={c.title} unit={c.unit} note={c.note} rows={rowsFor(c, result.series)} lines={linesFor(c)} />;
            })}
          </div>
        </section>
      ))}
    </div>
  );
}
