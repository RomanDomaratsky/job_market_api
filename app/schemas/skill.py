from pydantic import BaseModel


class SkillStat(BaseModel):
    skill_name: str
    count: int
    share_percent: float  # частка вакансій у %

    class Config:
        orm_mode = True
