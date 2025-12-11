from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from psycopg2.extensions import connection

from app.core.security import get_current_user
from app.db.session import get_db
from app.schemas.skill import SkillStat
from app.schemas.user import User

router = APIRouter(
    prefix="/skills",
    tags=["skills"],
)


@router.get("/top", response_model=List[SkillStat])
def get_top_skills(
    limit: int = Query(50, ge=1, le=300, description="Кількість скілів (1–300)"),
    current_user: User = Depends(get_current_user),
    conn: connection = Depends(get_db),
):
    """
    Повертає топові скіли, доступно тільки для авторизованих.

    Для кожного скіла:
    - skill_name: назва скіла
    - count: скільки разів зустрічається
    - share_percent: у скількох % вакансій зустрічається
    """

    with conn.cursor() as cur:
        # 1) рахуємо загальну кількість вакансій
        cur.execute("SELECT COUNT(*) FROM jobs;")
        total_jobs_row = cur.fetchone()
        total_jobs = total_jobs_row[0] if total_jobs_row else 0

        if total_jobs == 0:
            raise HTTPException(status_code=400, detail="No jobs in database.")

        # 2) забираємо топ скілів
        cur.execute(
            """
            SELECT skill_name, count
            FROM skill_stats
            ORDER BY count DESC
            LIMIT %s;
            """,
            (limit,),
        )
        rows = cur.fetchall()

    result: List[SkillStat] = []
    for skill_name, count in rows:
        share = (count / total_jobs) * 100.0
        # округлимо до 2 знаків після коми для краси
        result.append(
            SkillStat(
                skill_name=skill_name,
                count=count,
                share_percent=round(share, 2),
            )
        )

    return result
