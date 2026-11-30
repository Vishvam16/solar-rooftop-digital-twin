import React from "react";
import { KPIS, fmtNumber } from "../format.js";

function delta(def, cur, base) {
  if (cur == null || base == null) return null;
  const d = cur - base;
  if (Math.abs(d) < 1e-9 * Math.max(1, Math.abs(base))) return { text: "same as baseline", tone: "flat" };
  const good = def.higherIsBetter ? d > 0 : d < 0;
  const sign = d > 0 ? "+" : "-";
  const text = def.delta === "pp" ? `${sign}${fmtNumber(Math.abs(d), 1)} pp vs baseline`
    : base !== 0 ? `${sign}${fmtNumber(Math.abs(d / base) * 100, 1)}% vs baseline` : `${sign}${fmtNumber(Math.abs(d), 1)} vs baseline`;
  return { text, tone: good ? "good" : "bad" };
}

export default function KpiGrid({ kpis, baseline, isBaseline }) {
  return (
    <div className="kpis">
      {KPIS.map((d) => {
        const dl = isBaseline ? null : delta(d, kpis[d.key], baseline[d.key]);
        return (
          <div className="kpi" key={d.key}>
            <div className="kpi-label">{d.label}</div>
            <div className="kpi-value">{d.fmt(kpis[d.key])}</div>
            {dl && <div className={`kpi-delta ${dl.tone}`}>{dl.text}</div>}
          </div>
        );
      })}
    </div>
  );
}
