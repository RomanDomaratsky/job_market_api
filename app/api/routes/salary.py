from fastapi import APIRouter, Depends
from psycopg2.extensions import connection

from app.core.security import get_current_user
from app.db.session import get_db
from app.schemas.prediction import (
    SalaryPredictionRequest,
    SalaryPredictionResponse,
)
from app.schemas.user import User
from app.services.salary_model import predict_salary

router = APIRouter(
    prefix="/predict",
    tags=["prediction"],
)


@router.post("/salary", response_model=SalaryPredictionResponse)
def predict_salary_endpoint(
    payload: SalaryPredictionRequest,
    current_user: User = Depends(get_current_user),  # 🔒 обов'язкова авторизація
    conn: connection = Depends(get_db),              # зараз не використовується, але лишаємо на майбутнє
):
    """
    Прогнозує середню зарплату для однієї вакансії.

    Вхід:
    - title: назва вакансії
    - description: опис вакансії
    - skills: список скілів (list[str])
    - category: категорія (напр. 'IT', 'Бухгалтерія')
    - location: місто / регіон

    Вихід:
    - predicted_salary: число (UAH / та ж валюта, на якій тренували модель)
    """

    y_pred = predict_salary(payload)
    return SalaryPredictionResponse(predicted_salary=y_pred)
