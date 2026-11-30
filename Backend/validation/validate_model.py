"""Validate that PySD executes the Vensim model correctly.

Usage (from the backend folder):
    python -m validation.validate_model                       # PySD vs independent reference
    python -m validation.validate_model --vensim run.csv      # also compare to a Vensim export

Vensim CSV: run the baseline in Vensim (Euler, TIME STEP 1), export all variables as CSV
(Time in first column / row-per-variable or column-per-variable are both accepted).
Exit code 1 if any variable differs by more than the tolerance.
"""
import argparse, sys
import numpy as np
import pandas as pd
from app.config import SERIES_VARS, PRESETS
from app.engine import PySDEngine
from validation.reference_model import simulate

TOL = 1e-6  # relative


def compare(a: pd.DataFrame, b: pd.DataFrame, label: str) -> bool:
    ok = True
    if len(a) != len(b):
        print(f"  [{label}] different number of time points: {len(a)} vs {len(b)}")
        return False
    for col in SERIES_VARS:
        x, y = a[col].values.astype(float), b[col].values.astype(float)
        scale = np.maximum(np.abs(y), 1e-9)
        err = np.max(np.abs(x - y) / np.maximum(scale, 1e-3 * np.max(np.abs(y)) + 1e-9))
        if err > TOL:
            ok = False
            print(f"  [{label}] {col}: max relative error {err:.2e}")
    return ok


def load_vensim_csv(path: str) -> pd.DataFrame:
    raw = pd.read_csv(path, index_col=0)
    if "Time" in raw.index:  # variables in rows
        raw = raw.T
        raw.index = raw.index.astype(float)
    raw.columns = [str(c).split(":")[0].strip() for c in raw.columns]
    return raw


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vensim", help="CSV exported from Vensim for the baseline run")
    args = ap.parse_args()

    eng = PySDEngine()
    print(f"PySD {eng.version}")
    failed = False
    cases = [(p["name"], p["params"]) for p in PRESETS] + [("s=0", {"s": 0.0}), ("CN=0", {"CN": 0.0}), ("S max=40000", {"S max": 40000})]
    for name, params in cases:
        ok = compare(eng.run(params), simulate(params), name)
        print(f"{'PASS' if ok else 'FAIL'}  PySD vs reference: {name}")
        failed |= not ok

    # state isolation: running a changed scenario must not change the next baseline run
    base1 = eng.run({})
    eng.run({"s": 0.9, "CN": 900000})
    base2 = eng.run({})
    iso = compare(base1, base2, "isolation")
    print(f"{'PASS' if iso else 'FAIL'}  no state carried between runs")
    failed |= not iso

    if args.vensim:
        v = load_vensim_csv(args.vensim)
        cols = [c for c in SERIES_VARS if c in v.columns]
        base = eng.run({})
        for c in cols:
            err = np.max(np.abs(base[c].values - v[c].values[: len(base)]) / (np.abs(v[c].values[: len(base)]) + 1e-9))
            print(f"{'PASS' if err < 1e-4 else 'FAIL'}  Vensim vs PySD {c}: max rel. error {err:.2e}")
            failed |= err >= 1e-4
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
