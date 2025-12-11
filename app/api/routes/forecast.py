# app/api/routes/forecast.py
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from psycopg2.extensions import connection as PGConnection
from app.db.session import get_db
from app.core.security import get_current_user
from app.schemas.forecast import (
    CategoryOut,
    ForecastPointOut,
    CategoryForecastResponse,
)

router = APIRouter(prefix="/forecast", tags=["forecast"])


@router.get("/categories", response_model=List[CategoryOut])
def list_categories(
    db: PGConnection = Depends(get_db),
    user=Depends(get_current_user),  # просто вимагаємо авторизацію
):
    """
    Повертає всі категорії (id, code, name) з таблиці categories.
    """
    cur = db.cursor()
    cur.execute(
        """
        SELECT id, code, name
        FROM categories
        ORDER BY name;
        """
    )
    rows = cur.fetchall()
    cur.close()

    return [
        CategoryOut(id=row[0], code=row[1], name=row[2])
        for row in rows
    ]


@router.get("/category/{code}", response_model=CategoryForecastResponse)
def get_category_forecast(
    code: str,
    horizon_days: int = Query(180, ge=1, le=365),
    db: PGConnection = Depends(get_db),
    user=Depends(get_current_user),
):
    """
    Останній прогноз по вказаній категорії (code),
    обрізаний по horizon_days.
    """
    cur = db.cursor()

    # 1) шукаємо категорію
    cur.execute(
        """
        SELECT id, code, name
        FROM categories
        WHERE code = %s;
        """,
        (code,),
    )
    row = cur.fetchone()
    if row is None:
        cur.close()
        raise HTTPException(status_code=404, detail="Категорію не знайдено")

    category = CategoryOut(id=row[0], code=row[1], name=row[2])

    # 2) шукаємо останній run_at
    cur.execute(
        """
        SELECT MAX(run_at)
        FROM category_forecast_points
        WHERE category_id = %s;
        """,
        (category.id,),
    )
    last_run = cur.fetchone()[0]
    if last_run is None:
        cur.close()
        raise HTTPException(
            status_code=404,
            detail="Для цієї категорії немає прогнозів",
        )

    # 3) тягнемо точки прогнозу до потрібного горизонту
    cur.execute(
        """
        SELECT target_date, yhat, yhat_lower, yhat_upper
        FROM category_forecast_points
        WHERE category_id = %s
          AND run_at = %s
          AND horizon_days <= %s
        ORDER BY target_date;
        """,
        (category.id, last_run, horizon_days),
    )
    rows = cur.fetchall()
    cur.close()

    if not rows:
        raise HTTPException(
            status_code=404,
            detail="Прогнозні точки не знайдені",
        )

    points = [
        ForecastPointOut(
            date=r[0],
            yhat=r[1],
            yhat_lower=r[2],
            yhat_upper=r[3],
        )
        for r in rows
    ]

    return CategoryForecastResponse(
        category=category,
        run_at=last_run,
        points=points,
    )
