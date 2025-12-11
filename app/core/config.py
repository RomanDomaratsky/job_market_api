import os
from dotenv import load_dotenv
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    load_dotenv()
    DB_HOST: str = f"{os.getenv('DB_HOST')}"
    DB_NAME: str = f"{os.getenv('DB_NAME')}"
    DB_USER: str = f"{os.getenv('DB_USER')}"
    DB_PASSWORD: str = f"{os.getenv('DB_PASSWORD')}"
    DB_PORT: int = f"{os.getenv('DB_PORT')}"

    JWT_SECRET: str = f"{os.getenv('JWT_SECRET')}"          # заміни в .env
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 60 * 24      # 1 день

    class Config:
        env_file = ".env"


settings = Settings()
