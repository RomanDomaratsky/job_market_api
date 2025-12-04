from typing import Optional

from passlib.context import CryptContext
from psycopg2.extensions import connection

from app.schemas.user import UserCreate, User

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


def get_user_by_email(conn: connection, email: str) -> Optional[dict]:
    with conn.cursor() as cur:
        cur.execute(
            "SELECT id, email, password_hash FROM users WHERE email = %s",
            (email,),
        )
        row = cur.fetchone()
    if not row:
        return None
    return {"id": row[0], "email": row[1], "password_hash": row[2]}


def create_user(conn: connection, user_in: UserCreate) -> User:
    existing = get_user_by_email(conn, user_in.email)
    if existing:
        raise ValueError("User already exists")

    hashed = get_password_hash(user_in.password)
    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO users (email, password_hash)
            VALUES (%s, %s)
            RETURNING id, email
            """,
            (user_in.email, hashed),
        )
        row = cur.fetchone()
    conn.commit()
    return User(id=row[0], email=row[1])


def authenticate_user(conn: connection, email: str, password: str) -> Optional[dict]:
    user = get_user_by_email(conn, email)
    if not user:
        return None
    if not verify_password(password, user["password_hash"]):
        return None
    return user
