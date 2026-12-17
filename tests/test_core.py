import io
import numpy as np
import pytest
from pydantic import ValidationError
from src.csv_loader import load_sales_csv
from src.parser import demo_parse
from src.schemas import Decision
from src.simulation import margin, simulate

def example(): return Decision(current_price=30,new_price=33,unit_cost=12,monthly_sales=100,elasticity=-1.9,uncertainty=1.09)
def test_parser_returns_validated_main_case(): assert demo_parse("Et si j'augmente de 10 % le prix de mon t-shirt ?").new_price == 33
@pytest.mark.parametrize("field,value",[("current_price",0),("new_price",-2)])
def test_rejects_nonpositive_prices(field,value):
    data=example().model_dump();data[field]=value
    with pytest.raises(ValidationError): Decision.model_validate(data)
def test_coherent_assumptions():
    with pytest.raises(ValidationError): Decision(current_price=30,new_price=29,unit_cost=12,monthly_sales=100,elasticity=-1,uncertainty=1)
def test_margin_and_demand_formula():
    assert margin(30,12,100)==1800
    got=simulate(example().model_copy(update={"uncertainty":0,"sales_uncertainty_pct":0,"cost_uncertainty_pct":0}),10,3).samples["simulated_sales"].iloc[0]
    assert got == pytest.approx(100*(33/30)**-1.9)
def test_seed_percentiles_probability():
    a=simulate(example(),1000,9);b=simulate(example(),1000,9)
    assert np.array_equal(a.samples["margin_delta"],b.samples["margin_delta"])
    delta=a.samples["margin_delta"]
    for k,p in (("p5",5),("p50",50),("p95",95)): assert a.summary[k] == pytest.approx(np.percentile(delta,p))
    assert a.summary["probability_improve"] == pytest.approx((delta>0).mean())
    assert len(a.sensitivity)==3
    assert set(a.sensitivity["Hypothèse"])=={"Élasticité","Ventes mensuelles","Coût unitaire"}

def test_sensitivity_uses_variable_uncertainty():
    result=simulate(example(),2000,12)
    assert (result.sensitivity["Influence absolue"]>0).all()
def test_csv_import_and_errors():
    frame,note=load_sales_csv(io.BytesIO(b"date,quantity\n2026-01-01,3\nwrong,x\n"))
    assert len(frame)==1 and "ignorée" in note
    with pytest.raises(ValueError): load_sales_csv(io.BytesIO(b"foo,bar\na,b\n"))
