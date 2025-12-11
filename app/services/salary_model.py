from functools import lru_cache
from pathlib import Path
from typing import List, Optional

import joblib
import numpy as np
from scipy.sparse import csr_matrix, hstack
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import LabelEncoder
from xgboost import XGBRegressor

from app.schemas.prediction import SalaryPredictionRequest

SOFT_SKILLS = {
    "комунікабельність",
    "стресостійкість",
    "відповідальність",
    "активність",
    "пунктуальність",
    "дисциплінованість",
    "стабільність",
    "організованість",
    "уважність",
    "бажання розвиватися",
    "креативність",
    "уміння працювати в команді",
    "робота в команді",
    "лідерські якості",
    "мотивація",
    "ініціативність",
    "самоорганізація",
    "наполегливість",
    "швидке навчання",
}

BASE_DIR = Path(__file__).resolve().parents[2]  # .../job_market_api
MODELS_DIR = BASE_DIR / "models" / "salary"


@lru_cache
def load_salary_artifacts():
    model_path = MODELS_DIR / "salary_model_xgb.pkl"
    vec_path = MODELS_DIR / "job_text_vectorizer.pkl"
    skills_path = MODELS_DIR / "job_top_skills.pkl"
    cat_enc_path = MODELS_DIR / "job_category_encoder.pkl"
    loc_enc_path = MODELS_DIR / "job_location_encoder.pkl"

    model: XGBRegressor = joblib.load(model_path)
    vectorizer: TfidfVectorizer = joblib.load(vec_path)
    top_skills: List[str] = joblib.load(skills_path)
    cat_encoder: LabelEncoder = joblib.load(cat_enc_path)
    loc_encoder: LabelEncoder = joblib.load(loc_enc_path)

    return model, vectorizer, top_skills, cat_encoder, loc_encoder


def clean_skills(skills: Optional[List[str]]) -> List[str]:
    if not skills:
        return []

    cleaned: List[str] = []
    for s in skills:
        s_lower = str(s).lower().strip()
        if not s_lower:
            continue
        if s_lower in SOFT_SKILLS:
            continue
        if len(s_lower) < 2:
            continue
        cleaned.append(s_lower)
    return cleaned


def safe_label_transform(encoder: LabelEncoder, value: Optional[str]) -> int:
    """
    Акуратно кодуємо категорію/локацію.
    Якщо значення нове (немає в encoder.classes_), кидаємо в "базову" категорію 0.
    """
    if value is None:
        value = ""
    value = str(value)

    classes = list(encoder.classes_)
    if value in classes:
        return int(encoder.transform([value])[0])
    else:
        # кидаємо все невідоме в умовну "other" — тут це просто 0-й клас
        return 0


def build_features_for_job(req: SalaryPredictionRequest):
    model, vectorizer, top_skills, cat_encoder, loc_encoder = load_salary_artifacts()

    # ---------- 1. Текст: title + description ----------
    text = (req.title or "") + " " + (req.description or "")
    X_text = vectorizer.transform([text])

    # ---------- 2. Skills -> one-hot ----------
    cleaned_skills = clean_skills(req.skills or [])
    skill_set = set(cleaned_skills)
    skill_row = np.array([[1 if sk in skill_set else 0 for sk in top_skills]], dtype=np.float32)
    X_sk = csr_matrix(skill_row)

    # ---------- 3. Category / Location ----------
    cat_val = req.category if req.category is not None else ""
    loc_val = req.location if req.location is not None else ""

    cat_enc = safe_label_transform(cat_encoder, cat_val)
    loc_enc = safe_label_transform(loc_encoder, loc_val)

    X_catloc = csr_matrix([[float(cat_enc), float(loc_enc)]], dtype=np.float32)

    # ---------- 4. Комбінація ----------
    X = hstack([X_text, X_sk, X_catloc], format="csr").astype(np.float32)

    return model, X


def predict_salary(req: SalaryPredictionRequest) -> float:
    model, X = build_features_for_job(req)
    pred = model.predict(X)[0]
    return float(pred)
