"""Tests for the analysis layer. They run on the reference engine, so no PySD is needed;
run validation/validate_model.py to prove PySD matches the same equations."""
import pytest
from app import analysis
from app.config import PRESETS
from app.insights import build_insights
from validation.reference_model import simulate


class Ref:
    name = "reference"
    def run(self, params):
        return simulate(params)


E = Ref()


def test_baseline_runs_and_kpis_finite():
    r = analysis.run_scenario(E, {})
    assert len(r["series"]["time"]) == 121
    assert 0 < r["kpis"]["adoption_percent"] < 100


def test_changing_subsidy_changes_outputs_in_expected_direction():
    base = analysis.run_scenario(E, {})["kpis"]
    hi = analysis.run_scenario(E, {"s": 0.6})["kpis"]
    assert hi["adoption_percent"] > base["adoption_percent"]
    assert hi["cumulative_spend"] > base["cumulative_spend"]


def test_runs_are_independent():
    a = analysis.run_scenario(E, {})["kpis"]
    analysis.run_scenario(E, {"s": 0.9})
    assert analysis.run_scenario(E, {})["kpis"] == a


@pytest.mark.parametrize("bad", [{"s": 2}, {"s": "x"}, {"nope": 1}, {"s": float("nan")}, {"tau B": 0.2}])
def test_invalid_parameters_rejected(bad):
    with pytest.raises(ValueError):
        analysis.validate_params(bad)


def test_sensitivity_and_insights():
    res = analysis.sensitivity(E, {}, {"s": 0.3, "CN": 150000}, ["s", "CN"], 20)
    assert len(res["rows"]) == 2
    base = analysis.run_scenario(E, {})
    cur = analysis.run_scenario(E, PRESETS[3]["params"])
    ins = build_insights(cur, base, False)
    assert ins["observations"] and ins["assumptions"]
