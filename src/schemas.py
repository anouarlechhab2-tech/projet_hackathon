from typing import Literal
from pydantic import BaseModel, Field, model_validator

class Decision(BaseModel):
    decision_type: Literal["price_increase"] = "price_increase"
    current_price: float = Field(gt=0)
    new_price: float = Field(gt=0)
    unit_cost: float = Field(ge=0)
    monthly_sales: int = Field(gt=0)
    elasticity: float = Field(ge=-5, le=0)
    uncertainty: float = Field(ge=0, le=3)
    sales_uncertainty_pct: float = Field(default=10, ge=0, le=100)
    cost_uncertainty_pct: float = Field(default=5, ge=0, le=50)
    missing_fields: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)
    origins: dict[str, str] = Field(default_factory=dict)
    @model_validator(mode="after")
    def coherent_prices(self):
        if self.new_price <= self.current_price:
            raise ValueError("Le nouveau prix doit être supérieur au prix actuel pour ce scénario.")
        if self.unit_cost >= self.current_price:
            raise ValueError("Le coût unitaire doit être inférieur au prix actuel.")
        return self
