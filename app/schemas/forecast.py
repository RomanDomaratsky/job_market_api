# app/schemas/forecast.py
from datetime import date, datetime
from typing import List, Optional

from pydantic import BaseModel


class CategoryOut(BaseModel):
    id: int
    code: str
    name: str


class ForecastPointOut(BaseModel):
    date: date
    yhat: float
    yhat_lower: Optional[float] = None
    yhat_upper: Optional[float] = None


class CategoryForecastResponse(BaseModel):
    category: CategoryOut
    run_at: datetime
    points: List[ForecastPointOut]
