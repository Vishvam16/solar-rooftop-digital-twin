import React, { useCallback, useEffect, useMemo, useState } from "react";
import { getModel, simulate } from "./api.js";
import PolicyPanel from "./components/PolicyPanel.jsx";
import KpiGrid from "./components/KpiGrid.jsx";
import Chart from "./components/Chart.jsx";
import ResultsView from "./components/ResultsView.jsx";
import InsightsView from "./components/InsightsView.jsx";
import { CHARTS, rowsFor, linesFor } from "./chartDefs.js";
import { exportRun } from "./csv.js";

const TABS = ["Overview", "Results", "Insights"];

export default function App() {
  const [model, setModel] = useState(null);
  const [values, setValues] = useState({});
  const [result, setResult] = useState(null);
  const [phase, setPhase] = useState("loading"); // loading | idle | running | error
  const [error, setError] = useState(null);
  const [lastRun, setLastRun] = useState(null);
  const [tab, setTab] = useState("Overview");

  const levers = model ? model.levers : [];
  const changedParams = useMemo(() => {
    const p = {};
    levers.forEach((l) => { const v = values[l.key]; if (v != null && !Number.isNaN(v) && Math.abs(v - l.baseline) > 1e-12) p[l.key] = v; });
    return p;
  }, [levers, values]);
  const anyInvalid = levers.some((l) => { const v = values[l.key]; return v == null || Number.isNaN(v) || v < l.min || v > l.max; });

  const run = useCallback(async (params) => {
    setPhase("running"); setError(null);
    try {
      const r = await simulate(params);
      setResult(r); setPhase("idle"); setLastRun(new Date());
    } catch (e) {
      setError(e.message); setPhase("error");
    }
  }, []);

  useEffect(() => {
    (async () => {
      try {
        const m = await getModel();
        setModel(m);
        setValues(Object.fromEntries(m.levers.map((l) => [l.key, l.baseline])));
        await run({});
      } catch (e) { setError(e.message); setPhase("error"); }
    })();
  }, [run]);

  const reset = () => {
    setValues(Object.fromEntries(levers.map((l) => [l.key, l.baseline])));
    run({});
  };

  if (!model) {
    return (
      <div className="boot">
        {phase === "error" ? (<><h1>Cannot start the simulator</h1><p className="error-box" role="alert">{error}</p><p>Start the backend (see README), then reload this page.</p></>) : <p>Loading model</p>}
      </div>
    );
  }

  const isBaseline = result && Object.keys(result.params).length === 0;
  const modified = Object.keys(changedParams).length;
  const byId = Object.fromEntries(CHARTS.map((c) => [c.id, c]));
  const status = { loading: "Loading", idle: "Ready", running: "Running simulation", error: "Error" }[phase];

  return (
    <div className="app">
      <header className="top">
        <div>
          <h1>Rooftop Solar Policy Simulator</h1>
          <p>Test how subsidy, awareness and installer-workforce policies change rooftop solar adoption, grid demand and government spending over 10 years. Every result is produced by running the Vensim model.</p>
        </div>
        <div className="status" role="status" aria-live="polite">
          <span className={`pill ${phase}`}>{status}</span>
          <span className="status-detail">
            {phase === "running" ? "Running the model" : lastRun ? `Last run ${lastRun.toLocaleTimeString()}` : ""}
            {` · engine: ${model.engine}`}
          </span>
        </div>
      </header>

      <div className="layout">
        <PolicyPanel levers={levers} values={values} running={phase === "running"} anyInvalid={anyInvalid}
          onChange={(k, v) => setValues((s) => ({ ...s, [k]: v }))} onRun={() => run(changedParams)} onReset={reset} />

        <main>
          {error && <p className="error-box" role="alert">{error}</p>}
          {modified > 0 && result && JSON.stringify(result.params) !== JSON.stringify(changedParams) && (
            <p className="notice">The controls have changed since the last run. Select Run simulation to update the results.</p>
          )}
          <nav className="tabs" role="tablist">
            {TABS.map((t) => <button key={t} role="tab" aria-selected={tab === t} className={tab === t ? "active" : ""} onClick={() => setTab(t)}>{t}</button>)}
            <span className="spacer" />
            <button className="btn small" disabled={!result} onClick={() => exportRun(result, isBaseline ? "baseline" : "policy_run")}>Export results CSV</button>
          </nav>

          {!result ? <p className="empty">Running the baseline simulation.</p> : (
            <div className={phase === "running" ? "busy" : ""}>
              {tab === "Overview" && (
                <>
                  <p className="lead">{isBaseline ? "Showing the baseline: the model with its default policy settings." : `Showing your policy run (${Object.keys(result.params).length} setting${Object.keys(result.params).length > 1 ? "s" : ""} changed). Differences are measured against the baseline.`} Values are at month 120 unless stated.</p>
                  <KpiGrid kpis={result.kpis} baseline={result.baseline_kpis} isBaseline={isBaseline} />
                  <div className="chart-grid two">
                    {["adoption", "cumulative"].map((id) => <Chart key={id} title={byId[id].title} unit={byId[id].unit} rows={rowsFor(byId[id], result.series)} lines={linesFor(byId[id])} />)}
                  </div>
                </>
              )}
              {tab === "Results" && <ResultsView result={result} />}
              {tab === "Insights" && <InsightsView insights={result.insights} notes={model.notes} derived={model.derived} isBaseline={isBaseline} />}
            </div>
          )}
        </main>
      </div>
    </div>
  );
}
