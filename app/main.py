from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import auth, skills, salary, time_to_hire, forecast

app = FastAPI(title="Job Analytics API")

# 👇 дозволяємо запити з фронтенда
origins = [
    "http://localhost:5173",  # Vite
    "http://localhost:3000",  # якщо будеш на CRA
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(skills.router)
app.include_router(salary.router)
app.include_router(time_to_hire.router)
app.include_router(forecast.router, tags=["forecast"])  # ⬅ новий
