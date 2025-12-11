from pydantic import BaseModel
from typing import List, Optional


class SalaryPredictionRequest(BaseModel):
    title: str
    description: str
    skills: Optional[List[str]] = None
    category: Optional[str] = None
    location: Optional[str] = None


class SalaryPredictionResponse(BaseModel):
    predicted_salary: float  # у тій самій валюті, що й у train-даних (ймовірно UAH)
