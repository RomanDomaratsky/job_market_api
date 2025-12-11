from pydantic import BaseModel
from typing import List, Optional


class TimeToHirePredictionRequest(BaseModel):
    title: str
    description: str
    skills: Optional[List[str]] = None
    category: Optional[str] = None
    location: Optional[str] = None
    salary_average: Optional[float] = None  # можна не передавати, тоді візьмемо медіану


class TimeToHirePredictionResponse(BaseModel):
    predicted_time_to_hire_days: int  # округлені дні
