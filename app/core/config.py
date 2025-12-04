from pydantic import BaseSettings


class Settings(BaseSettings):
    DB_HOST: str = "localhost"
    DB_NAME: str = "mydatabase"
    DB_USER: str = "postgres"
    DB_PASSWORD: str = "postgres"
    DB_PORT: int = 5432

    JWT_SECRET: str = "change_me"          # заміни в .env
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 60 * 24      # 1 день

    class Config:
        env_file = ".env"


settings = Settings()
