"""Independent Euler re-implementation of the Vensim equations.

PURPOSE: validation oracle only. It is used to
  * check that PySD reproduces the .mdl equations (validate_model.py), and
  * let the analysis code be tested on machines without PySD.
It is NOT used by the dashboard unless SOLAR_ENGINE=reference is set explicitly.
Every constant is read from the .mdl, nothing is hardcoded here.
Equations are copied one-to-one from the .mdl (Euler, TIME STEP as in the file).
"""
import math
import numpy as np
import pandas as pd
from app.config import MDL_PATH, SERIES_VARS
from app.mdl_parser import parse_constants


def simulate(overrides: dict | None = None) -> pd.DataFrame:
    c = parse_constants(MDL_PATH)
    c.update(overrides or {})
    dt, t0, tf = c["TIME STEP"], c["INITIAL TIME"], c["FINAL TIME"]
    H, B, A, K, W, N, F, E = c["H Init"], c["B Init"], c["A Init"], c["K Init"], c["W Init"], c["N Init"], c["F Init"], c["E Init"]
    rows, times = [], []
    steps = int(round((tf - t0) / dt))
    for i in range(steps + 1):
        t = t0 + i * dt
        tot = H + A + B
        Imax = N * c["q N"]
        I = Imax * (1 - math.exp(-B / (Imax * c["tau B"] + c["epsilon"])))
        Csolar = c["S avg"] * c["C kW"]
        Ssub = min(c["s"] * Csolar, c["S max"])
        Z = c["beta 0"] + c["beta s"] * c["s"] + c["beta 1"] * W + c["beta 2"] * (A / tot)
        P = 1 / (1 + math.exp(-Z))
        D = c["lambda_0"] * H * P
        GH = c["g H"] * tot
        EW, EN, ES = c["CW"], c["CN"], I * Ssub
        GW = c["alpha C"] * (EW / (EW + c["C 0"])) * (1 - W)
        SW = c["alpha S"] * (A / (H + A + B + c["epsilon"])) * (1 - W)
        LW = c["delta W"] * W
        TN, LN = c["delta N"] * EN, c["delta N"] * N
        Gsolar = K * (c["Y annual"] / 12)
        Dtot = tot * c["e H"]
        Gself = min(Gsolar, Dtot)
        Dimp = Dtot - Gself
        Gexp = max(0.0, Gsolar - Dtot)
        # PULSE TRAIN(0, TIME STEP, 12, FINAL TIME): one TIME STEP-wide pulse every 12 months
        pulse = 1.0 if (t - t0) % 12 < dt - 1e-9 and t <= tf else 0.0
        GF = c["Annual Budget Allocation"] / dt * pulse
        rows.append({
            "H": H, "B": B, "A": A, "K": K, "W": W, "N": N, "F": F, "E": E,
            "I": I, "I max": Imax, "P adopt": P, "Z": Z,
            "D total": Dtot, "G solar": Gsolar, "G self": Gself, "G export": Gexp,
            "D import": Dimp, "D net": Dimp - Gexp, "Avg Grid Power Import": Dimp / c["Hours Per Month"],
            "ES": ES, "EW": EW, "EN": EN, "E total": ES + EW + EN,
            "Adoption Percent": 100 * A / tot, "Total Households": tot,
        })
        times.append(t)
        H += (GH - D) * dt
        B += (D - I) * dt
        A += I * dt
        K += I * c["S avg"] * dt
        W += (GW + SW - LW) * dt
        N += (TN - LN) * dt
        F += (GF - ES - EW - EN) * dt
        E += (ES + EW + EN) * dt
    df = pd.DataFrame(rows, index=pd.Index(times, name="time"))
    return df[SERIES_VARS]
