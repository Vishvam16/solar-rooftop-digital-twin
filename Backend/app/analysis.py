"""Post-processing of raw model output: derived series, KPIs, validation, sensitivity.

Derived quantities are computed ONLY from variables that the Vensim model outputs;
each one is listed in DERIVED so the UI can label it as derived.
"""
import math
import numpy as np
import pandas as pd
from .config import LEVERS, SENSITIVITY_METRICS

DERIVED = {
    "Grid Dependence Percent": "100 x D import / D total (proxy for reliance on the grid; the model has no reliability variable)",
    "Cumulative Subsidy Spend": "running total of ES x time step",
    "Cumulative Campaign Spend": "running total of EW x time step",
    "Cumulative Workforce Spend": "running total of EN x time step",
    "Budget Gap": "max(0, -F): spending in excess of the available budget stock",
    "Capacity Utilisation Percent": "100 x I / I max",
}


def _clean(x):
    if x is None:
        return None
    x = float(x)
    return x if math.isfinite(x) else None


def add_derived(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    dt = float(np.diff(df.index.values).mean()) if len(df) > 1 else 1.0
    with np.errstate(divide="ignore", invalid="ignore"):
        df["Grid Dependence Percent"] = np.where(df["D total"] > 0, 100 * df["D import"] / df["D total"], 0.0)
        df["Capacity Utilisation Percent"] = np.where(df["I max"] > 0, 100 * df["I"] / df["I max"], 0.0)
    for src, name in (("ES", "Cumulative Subsidy Spend"), ("EW", "Cumulative Campaign Spend"), ("EN", "Cumulative Workforce Spend")):
        df[name] = (df[src].cumsum() - df[src]) * dt  # value at t = integral of the flow up to t (Euler)
    df["Budget Gap"] = np.maximum(0.0, -df["F"])
    return df


def compute_kpis(df: pd.DataFrame) -> dict:
    f, first = df.iloc[-1], df.iloc[0]
    added = f["A"] - first["A"]
    neg = df.index[df["F"] < 0]
    zero_import = df.index[df["D import"] <= 1e-9]
    k = {
        "adoption_percent": f["Adoption Percent"],
        "adopters": f["A"],
        "installed_capacity_mw": f["K"] / 1000,
        "backlog": f["B"],
        "installer_teams": f["N"],
        "installation_capacity": f["I max"],
        "awareness": f["W"],
        "capacity_utilisation_pct": f["Capacity Utilisation Percent"],
        "demand_gwh": f["D total"] / 1e6,
        "grid_import_gwh": f["D import"] / 1e6,
        "net_demand_gwh": f["D net"] / 1e6,
        "grid_dependence_pct": f["Grid Dependence Percent"],
        "avg_grid_import_mw": f["Avg Grid Power Import"] / 1000,
        "peak_avg_grid_import_mw": df["Avg Grid Power Import"].max() / 1000,
        "cumulative_spend": f["E"],
        "cumulative_subsidy": f["Cumulative Subsidy Spend"],
        "cumulative_campaign": f["Cumulative Campaign Spend"],
        "cumulative_workforce": f["Cumulative Workforce Spend"],
        "budget_balance": f["F"],
        "max_budget_gap": df["Budget Gap"].max(),
        "first_negative_budget_month": float(neg[0]) if len(neg) else None,
        "first_zero_import_month": float(zero_import[0]) if len(zero_import) else None,
        "cost_per_added_adopter": (f["Cumulative Subsidy Spend"] / added) if added > 1e-9 else None,
        "added_adopters": added,
    }
    return {key: _clean(v) for key, v in k.items()}


def series_to_json(df: pd.DataFrame) -> dict:
    out = {"time": [float(t) for t in df.index]}
    for col in df.columns:
        out[col] = [_clean(v) for v in df[col].values]
    return out


# ---------------------------------------------------------------- parameters
def lever_index() -> dict:
    return {l["key"]: l for l in LEVERS}


def validate_params(params: dict) -> dict:
    """Return clean float params or raise ValueError with a message the user can act on."""
    idx, clean = lever_index(), {}
    for key, val in (params or {}).items():
        if key not in idx:
            raise ValueError(f"'{key}' is not a policy parameter of this dashboard.")
        try:
            v = float(val)
        except (TypeError, ValueError):
            raise ValueError(f"{idx[key]['label']}: '{val}' is not a number.")
        if not math.isfinite(v):
            raise ValueError(f"{idx[key]['label']}: value must be a finite number.")
        lo, hi = idx[key]["min"], idx[key]["max"]
        if v < lo or v > hi:
            raise ValueError(f"{idx[key]['label']}: {v:g} is outside the allowed range {lo:g} to {hi:g}.")
        clean[key] = v
    return clean


# ---------------------------------------------------------------- running
def run_scenario(engine, params: dict) -> dict:
    clean = validate_params(params)
    df = add_derived(engine.run(clean))
    return {"params": clean, "series": series_to_json(df), "kpis": compute_kpis(df)}


def sensitivity(engine, base_params: dict, baselines: dict, keys: list, delta_pct: float = 20.0) -> dict:
    """One-at-a-time sensitivity: move each parameter by -/+delta_pct % of its current value
    (clipped to its allowed range) and re-run the real model."""
    idx = lever_index()
    base_clean = validate_params(base_params)
    base = run_scenario(engine, base_clean)["kpis"]
    rows = []
    for key in keys:
        if key not in idx:
            raise ValueError(f"'{key}' is not a policy parameter of this dashboard.")
        lv = idx[key]
        cur = base_clean.get(key, baselines[key])
        span = lv["max"] - lv["min"]
        step = abs(cur) * delta_pct / 100 if cur != 0 else 0.1 * span
        lo_v, hi_v = max(lv["min"], cur - step), min(lv["max"], cur + step)
        k_lo = run_scenario(engine, {**base_clean, key: lo_v})["kpis"]
        k_hi = run_scenario(engine, {**base_clean, key: hi_v})["kpis"]
        row = {"key": key, "label": lv["label"], "low_value": lo_v, "high_value": hi_v, "current_value": cur, "metrics": {}}
        for m in SENSITIVITY_METRICS:
            b, lo, hi = base.get(m), k_lo.get(m), k_hi.get(m)
            row["metrics"][m] = {"base": b, "low": lo, "high": hi,
                                 "swing": (hi - lo) if (lo is not None and hi is not None) else None}
        rows.append(row)
    return {"delta_pct": delta_pct, "base_kpis": base, "rows": rows,
            "metrics": {k: {"label": v[0], "higher_is_better": v[1]} for k, v in SENSITIVITY_METRICS.items()}}
