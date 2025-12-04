from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from psycopg2.extensions import connection

from app.core.security import create_access_token, get_current_user
from app.db import users as users_repo
from app.db.session import get_db
from app.schemas.auth import Token
from app.schemas.user import UserCreate, User

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=User)
def register(user_in: UserCreate, conn: connection = Depends(get_db)):
    """
    Реєстрація нового користувача.
    """
    try:
        user = users_repo.create_user(conn, user_in)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User already exists",
        )
    return user


@router.post("/login", response_model=Token)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    conn: connection = Depends(get_db),
):
    """
    Логін: отримує email+password, повертає JWT.
    form_data.username = email
    """
    user = users_repo.authenticate_user(conn, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Incorrect email or password",
        )

    access_token = create_access_token(data={"sub": user["email"]})
    return Token(access_token=access_token)


@router.get("/me", response_model=User)
async def read_me(current_user: User = Depends(get_current_user)):
    """
    Перевірка токена: повертає поточного юзера.
    """
    return current_user
