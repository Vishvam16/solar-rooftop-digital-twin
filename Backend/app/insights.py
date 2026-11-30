"""Plain-language insights generated from real simulation output.

Observations compare the current run against the baseline run. Every number comes from
the two simulations; the wording only describes them. Assumptions are listed separately.
"""


def _crore(rs):
    return f"Rs {rs / 1e7:,.1f} crore"


def _pp(x):
    return f"{abs(x):.1f} percentage points"


def build_insights(cur: dict, base: dict, is_baseline: bool) -> dict:
    k, b = cur["kpis"], base["kpis"]
    obs = []

    if is_baseline:
        obs.append(f"Baseline: {k['adoption_percent']:.1f}% of households have rooftop solar after 10 years "
                   f"({k['adopters']:,.0f} households), with cumulative government spending of {_crore(k['cumulative_spend'])}.")
    else:
        d_ad = k["adoption_percent"] - b["adoption_percent"]
        if abs(d_ad) < 0.05:
            obs.append("Adoption after 10 years is essentially unchanged from the baseline.")
        else:
            word = "higher" if d_ad > 0 else "lower"
            obs.append(f"Adoption after 10 years is {_pp(d_ad)} {word} than baseline "
                       f"({k['adoption_percent']:.1f}% vs {b['adoption_percent']:.1f}%), "
                       f"a difference of {abs(k['adopters'] - b['adopters']):,.0f} households.")

        ds = k["cumulative_spend"] - b["cumulative_spend"]
        if b["cumulative_spend"] > 0 and abs(ds) / b["cumulative_spend"] > 0.01:
            ratio = k["cumulative_spend"] / b["cumulative_spend"]
            obs.append(f"Cumulative government spending is {_crore(k['cumulative_spend'])}, "
                       f"{'up' if ds > 0 else 'down'} {abs(ds) / b['cumulative_spend'] * 100:.0f}% versus baseline ({ratio:.2f}x).")
        if k["cost_per_added_adopter"] and b["cost_per_added_adopter"]:
            obs.append(f"Subsidy cost per added adopter is Rs {k['cost_per_added_adopter']:,.0f} "
                       f"(baseline Rs {b['cost_per_added_adopter']:,.0f}).")
        # marginal efficiency: extra adopters per extra crore
        if ds > 1e5 and abs(k["adopters"] - b["adopters"]) >= 1:
            per = (k["adopters"] - b["adopters"]) / (ds / 1e7)
            obs.append(f"Compared with baseline, each extra Rs 1 crore spent is associated with {per:,.0f} "
                       f"{'more' if per >= 0 else 'fewer'} adopting households.")

    # demand
    dg = k["grid_dependence_pct"] - b["grid_dependence_pct"]
    if k["first_zero_import_month"] is not None:
        obs.append(f"Aggregate solar generation exceeds household demand from month {k['first_zero_import_month']:.0f}, "
                   "so grid imports fall to zero in the model from then on. Beyond that point, extra adoption only adds exports.")
    elif not is_baseline and abs(dg) >= 0.5:
        obs.append(f"Grid dependence at month 120 is {k['grid_dependence_pct']:.1f}% of demand, "
                   f"{'higher' if dg > 0 else 'lower'} than baseline ({b['grid_dependence_pct']:.1f}%).")
    else:
        obs.append(f"Grid imports at month 120 are {k['grid_import_gwh']:.2f} GWh/month "
                   f"({k['grid_dependence_pct']:.1f}% of demand).")

    # infrastructure
    util = k["capacity_utilisation_pct"]
    if util >= 90 and k["backlog"] > 0.05 * k["adopters"]:
        obs.append(f"Installation capacity looks like a limiting factor: installers are running at {util:.0f}% of capacity "
                   f"with a backlog of {k['backlog']:,.0f} households at month 120.")
    else:
        obs.append(f"Installation capacity is not binding at month 120 (utilisation {util:.0f}%, backlog {k['backlog']:,.0f} households, "
                   f"{k['installer_teams']:.0f} installer teams).")

    # budget
    if k["first_negative_budget_month"] is not None:
        obs.append(f"Spending exceeds the available budget from month {k['first_negative_budget_month']:.0f}; the largest gap is "
                   f"{_crore(k['max_budget_gap'])}. The model does not cut spending when the budget runs out, so this shows an unfunded commitment.")
    else:
        obs.append(f"Spending stays within the available budget; the balance at month 120 is {_crore(k['budget_balance'])}.")

    assumptions = [
        "Default parameter values are illustrative calibrations in the Vensim model, not measured data; read results as relative comparisons.",
        "Grid dependence is a proxy for supply reliability. The model contains no outage or reserve-margin variable.",
        "The standard scenarios (high subsidy, infrastructure expansion, combined) are example policy bundles chosen for this dashboard.",
        "Statements about 'effectiveness' compare model runs only; they do not account for political, legal or fiscal constraints outside the model.",
    ]
    return {"observations": obs, "assumptions": assumptions}


def rank_scenarios(scenarios: list) -> dict:
    """Pick best scenarios per objective from already-run scenarios (each: name + kpis)."""
    def best(key, high):
        vals = [(s["name"], s["kpis"][key]) for s in scenarios if s["kpis"].get(key) is not None]
        if not vals:
            return None
        n, v = (max if high else min)(vals, key=lambda x: x[1])
        return {"name": n, "value": v}
    return {
        "highest_adoption": best("adoption_percent", True),
        "lowest_spend": best("cumulative_spend", False),
        "lowest_grid_dependence": best("grid_dependence_pct", False),
        "lowest_cost_per_added_adopter": best("cost_per_added_adopter", False),
    }
