from fastapi import FastAPI

from app.api.routes import auth

app = FastAPI(title="Job Analytics API")

app.include_router(auth.router)
