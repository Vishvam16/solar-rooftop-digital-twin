"""Independent Euler implementation of the current Vensim model."""

import math
import numpy as np
import pandas as pd

from app.config import MDL_PATH, SERIES_VARS
from app.mdl_parser import parse_constants


def simulate(overrides: dict | None = None) -> pd.DataFrame:

    c = parse_constants(MDL_PATH)
    c.update(overrides or {})

    dt = c["TIME STEP"]
    t0 = c["INITIAL TIME"]
    tf = c["FINAL TIME"]

    H = c["H Init"]
    B = c["B Init"]
    A = c["A Init"]
    K = c["K Init"]
    W = c["W Init"]
    N = c["N Init"]
    F = c["F Init"]
    E = c["E Init"]

    rows = []
    times = []

    steps = int(round((tf - t0) / dt))

    for i in range(steps + 1):

        t = t0 + i * dt

        # Aggregate households
        total_households = H + A + B

        # Installation capacity and adoption
        Imax = N * c["q N"]

        I = Imax * (
            1 - math.exp(
                -B / (Imax * c["tau B"] + c["epsilon"])
            )
        )

        Z = (
            c["beta 0"]
            + c["beta s"] * c["s"]
            + c["beta 1"] * W
            + c["beta 2"] * (A / total_households)
        )

        P = 1 / (1 + math.exp(-Z))

        D = c["lambda_0"] * H * P

        # Household formation
        GH = c["g H"] * total_households

        # Solar installation cost and subsidy
        Csolar = c["S avg"] * c["C kW"]
        Ssub = min(c["s"] * Csolar, c["S max"])

        # Government budget allocation pulse
        pulse = (
            1.0
            if (t - t0) % 12 < dt - 1e-9 and t < tf
            else 0.0
        )

        GF = (
            c["Annual Budget Allocation"] / dt
        ) * pulse

        # Desired government expenditure
        ES_desired = I * Ssub
        EW_desired = c["CW"]
        EN_desired = c["CN"]

        total_desired = (
            ES_desired + EW_desired + EN_desired
        )

        # Current budget constraint
        if total_desired > 0:
            budget_ratio = min(
                1.0,
                max(
                    0.0,
                    (F + GF * dt) / (total_desired * dt)
                )
            )
        else:
            budget_ratio = 1.0

        # Actual government expenditure
        ES = ES_desired * budget_ratio
        EW = EW_desired * budget_ratio
        EN = EN_desired * budget_ratio

        # Awareness
        GW = (
            c["alpha C"]
            * (EW / (EW + c["C 0"]))
            * (1 - W)
        )

        SW = (
            c["alpha S"]
            * (A / (H + A + B + c["epsilon"]))
            * (1 - W)
        )

        LW = c["delta W"] * W

        # Workforce
        TN = c["delta N"] * EN
        LN = c["delta N"] * N

        # Solar generation and electricity demand
        Gsolar = K * (c["Y annual"] / 12)

        Dtot = total_households * c["e H"]

        Gself = min(Gsolar, Dtot)
        Dimp = Dtot - Gself
        Gexp = max(0.0, Gsolar - Dtot)
        Dnet = Dimp - Gexp

        # Record current values before stock updates
        rows.append({
            "H": H,
            "B": B,
            "A": A,
            "K": K,
            "W": W,
            "N": N,
            "F": F,
            "E": E,
            "I": I,
            "I max": Imax,
            "P adopt": P,
            "Z": Z,
            "D total": Dtot,
            "G solar": Gsolar,
            "G self": Gself,
            "G export": Gexp,
            "D import": Dimp,
            "D net": Dnet,
            "Avg Grid Power Import": (
                Dimp / c["Hours Per Month"]
            ),
            "ES": ES,
            "EW": EW,
            "EN": EN,
            "E total": ES + EW + EN,
            "Adoption Percent": 100 * A / total_households,
            "Total Households": total_households,
        })

        times.append(t)

        # Euler stock updates
        H += (GH - D) * dt
        B += (D - I) * dt
        A += I * dt
        K += I * c["S avg"] * dt
        W += (GW + SW - LW) * dt
        N += (TN - LN) * dt
        F += (GF - ES - EW - EN) * dt
        E += (ES + EW + EN) * dt

    df = pd.DataFrame(
        rows,
        index=pd.Index(times, name="time")
    )

    return df[SERIES_VARS]
