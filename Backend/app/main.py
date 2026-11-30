"""FastAPI backend for the Rooftop Solar policy dashboard.

Run:  uvicorn app.main:app --reload --port 8000     (from the backend folder)
"""
import os
from typing import Dict, List, Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from . import analysis
from .config import LEVERS, MDL_PATH, MODEL_NOTES, PRESETS, SENSITIVITY_METRICS
from .engine import make_engine
from .insights import build_insights, rank_scenarios
from .mdl_parser import parse_constants

app = FastAPI(title="Rooftop Solar Policy Simulation API", version="1.0")
FRONTEND_URL = os.environ.get("FRONTEND_URL", "")

ALLOWED_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

if FRONTEND_URL:
    ALLOWED_ORIGINS.append(FRONTEND_URL)

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)

CONSTANTS = parse_constants(MDL_PATH)
BASELINES = {l["key"]: CONSTANTS[l["key"]] for l in LEVERS}  # raises KeyError at start-up if a lever is not in the .mdl
ENGINE = make_engine(os.environ.get("SOLAR_ENGINE", "pysd"))


class SimRequest(BaseModel):
    params: Dict[str, float] = Field(default_factory=dict)


class SensitivityRequest(BaseModel):
    params: Dict[str, float] = Field(default_factory=dict)
    parameters: Optional[List[str]] = None
    delta_pct: float = Field(20.0, gt=0, le=90)


class RankRequest(BaseModel):
    scenarios: List[dict]


def _guard(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as e:  # invalid user input
        raise HTTPException(status_code=422, detail=str(e))
    except HTTPException:
        raise
    except Exception as e:  # model/engine failure: report, never crash the server
        raise HTTPException(status_code=500, detail=f"Simulation failed: {e}")


@app.get("/api/health")
def health():
    return {"status": "ok", "engine": ENGINE.name, "engine_version": getattr(ENGINE, "version", None)}


@app.get("/api/model")
def model_info():
    levers = [{**l, "baseline": BASELINES[l["key"]]} for l in LEVERS]
    return {
        "title": "Rooftop Solar Adoption Policy Simulator",
        "controls": {k: CONSTANTS[k] for k in ("INITIAL TIME", "FINAL TIME", "TIME STEP")},
        "levers": levers,
        "presets": PRESETS,
        "derived": analysis.DERIVED,
        "sensitivity_metrics": {k: {"label": v[0], "higher_is_better": v[1]} for k, v in SENSITIVITY_METRICS.items()},
        "notes": MODEL_NOTES,
        "engine": ENGINE.name,
    }


@app.post("/api/simulate")
def simulate(req: SimRequest):
    def go():
        cur = analysis.run_scenario(ENGINE, req.params)
        is_base = not req.params
        base = cur if is_base else analysis.run_scenario(ENGINE, {})
        return {**cur, "baseline_kpis": base["kpis"], "insights": build_insights(cur, base, is_base)}
    return _guard(go)


@app.post("/api/scenarios/presets")
def run_presets():
    def go():
        out = []
        for p in PRESETS:
            r = analysis.run_scenario(ENGINE, p["params"])
            out.append({"id": p["id"], "name": p["name"], "description": p["description"], **r})
        base = out[0]
        for o in out:
            o["insights"] = build_insights(o, base, o["id"] == "baseline")
        return {"scenarios": out, "ranking": rank_scenarios(out)}
    return _guard(go)


@app.post("/api/scenarios/rank")
def rank(req: RankRequest):
    return _guard(lambda: rank_scenarios(req.scenarios))


@app.post("/api/sensitivity")
def run_sensitivity(req: SensitivityRequest):
    keys = req.parameters or [l["key"] for l in LEVERS]
    return _guard(analysis.sensitivity, ENGINE, req.params, BASELINES, keys, req.delta_pct)
