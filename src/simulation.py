from dataclasses import dataclass
import numpy as np
import pandas as pd
from .schemas import Decision

@dataclass
class SimulationResult:
    samples: pd.DataFrame
    summary: dict
    sensitivity: pd.DataFrame

def margin(price, cost, quantity):
    return (np.asarray(price) - np.asarray(cost)) * np.asarray(quantity)

def simulate(d: Decision, n: int = 1000, seed: int = 42) -> SimulationResult:
    rng = np.random.default_rng(seed)
    elasticity = np.clip(rng.normal(d.elasticity, d.uncertainty, n), -5, 0)
    q0 = np.maximum(0, rng.normal(d.monthly_sales, d.monthly_sales*d.sales_uncertainty_pct/100, n))
    cost = np.clip(rng.normal(d.unit_cost, d.unit_cost*d.cost_uncertainty_pct/100, n), 0, d.current_price*.99)
    q1 = np.maximum(0, q0 * (d.new_price / d.current_price) ** elasticity)
    base = margin(d.current_price, cost, q0)
    scenario = margin(d.new_price, cost, q1)
    delta = scenario - base
    base_revenue = d.current_price*q0
    scenario_revenue = d.new_price*q1
    revenue_delta = scenario_revenue-base_revenue
    samples = pd.DataFrame({"elasticity":elasticity, "simulated_sales":q1, "baseline_margin":base, "scenario_margin":scenario, "margin_delta":delta,
                            "baseline_revenue":base_revenue,"scenario_revenue":scenario_revenue,"revenue_delta":revenue_delta})
    summary = {"baseline_margin":float(base.mean()), "mean":float(delta.mean()), "p5":float(np.percentile(delta,5)), "p50":float(np.percentile(delta,50)), "p95":float(np.percentile(delta,95)), "probability_improve":float(np.mean(delta > 0)), "scenario_mean_margin":float(scenario.mean()), "baseline_revenue":float(base_revenue.mean()), "scenario_mean_revenue":float(scenario_revenue.mean()), "revenue_p10":float(np.percentile(scenario_revenue,10)), "revenue_p50":float(np.percentile(scenario_revenue,50)), "revenue_p90":float(np.percentile(scenario_revenue,90)), "probability_revenue_improve":float(np.mean(revenue_delta>0)), "n":n}
    factors = {"Élasticité":elasticity,"Ventes mensuelles":q0,"Coût unitaire":cost}
    rows=[]
    for label, values in factors.items():
        corr=float(np.corrcoef(values,delta)[0,1]) if np.std(values) and np.std(delta) else 0.0
        rows.append({"Hypothèse":label,"Corrélation avec l'écart de marge":corr,"Influence absolue":abs(corr)})
    sensitivity=pd.DataFrame(rows).sort_values("Influence absolue",ascending=False).head(3)
    return SimulationResult(samples,summary,sensitivity)
