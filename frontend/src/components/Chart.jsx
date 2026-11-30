import React from "react";
import { ResponsiveContainer, LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, Legend } from "recharts";
import { fmtNumber } from "../format.js";

export const PALETTE = ["#1F5FA8", "#2E8B57", "#C98A1B", "#7A4FA3", "#B23A3A", "#2A8C99", "#6B7B8C"];

// rows: [{time, <dataKey>: value}], lines: [{dataKey, name, color, dashed}]
export default function Chart({ title, unit, rows, lines, note, height = 260 }) {
  return (
    <section className="chart">
      <header>
        <h3>{title}</h3>
        <span className="unit">{unit}</span>
      </header>
      <div style={{ width: "100%", height }}>
        <ResponsiveContainer>
          <LineChart data={rows} margin={{ top: 6, right: 12, bottom: 0, left: 0 }}>
            <CartesianGrid stroke="#E3E9EF" vertical={false} />
            <XAxis dataKey="time" tick={{ fontSize: 12, fill: "#5A6B7B" }} tickLine={false} axisLine={{ stroke: "#C9D3DC" }}
                   label={{ value: "Month", position: "insideBottomRight", offset: -2, fontSize: 12, fill: "#5A6B7B" }} />
            <YAxis tick={{ fontSize: 12, fill: "#5A6B7B" }} tickLine={false} axisLine={false} width={64}
                   tickFormatter={(v) => fmtNumber(v, Math.abs(v) < 10 ? 2 : 0)} />
            <Tooltip formatter={(v, n) => [fmtNumber(v, 2), n]} labelFormatter={(t) => `Month ${t}`} />
            {lines.length > 1 && <Legend wrapperStyle={{ fontSize: 12 }} />}
            {lines.map((l) => (
              <Line key={l.dataKey} type="monotone" dataKey={l.dataKey} name={l.name} stroke={l.color}
                    strokeWidth={2} dot={false} strokeDasharray={l.dashed ? "5 4" : undefined} isAnimationActive={false} />
            ))}
          </LineChart>
        </ResponsiveContainer>
      </div>
      {note && <p className="chart-note">{note}</p>}
    </section>
  );
}
