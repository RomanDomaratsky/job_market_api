from fastapi import APIRouter, Depends
from psycopg2.extensions import connection  # на майбутнє, якщо захочеш логувати в БД

from app.core.security import get_current_user
from app.db.session import get_db
from app.schemas.prediction_time_to_hire import (
    TimeToHirePredictionRequest,
    TimeToHirePredictionResponse,
)
from app.schemas.user import User
from app.services.time_to_hire_model import predict_time_to_hire

router = APIRouter(
    prefix="/predict",
    tags=["prediction"],
)


@router.post("/time_to_hire", response_model=TimeToHirePredictionResponse)
def predict_time_to_hire_endpoint(
    payload: TimeToHirePredictionRequest,
    current_user: User = Depends(get_current_user),  # 🔒 обовʼязково авторизований
    conn: connection = Depends(get_db),              # зараз не використовується
):
    """
    Прогнозує час (в днях), за який вакансія ймовірно закриється.

    Вхід:
    - title
    - description
    - skills: список скілів
    - category
    - location
    - salary_average (опціонально; якщо не передати — використаємо глобальну медіану)

    Вихід:
    - predicted_time_to_hire_days: int
    """
    days = predict_time_to_hire(payload)
    return TimeToHirePredictionResponse(predicted_time_to_hire_days=days)
