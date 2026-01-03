"""
Контроллер для аутентификации

Обрабатывает регистрацию и вход пользователей
"""
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, Response, HTTPException
from database import get_db
from repositories.user_repository.user_repository import UserRepository
from facade import register_user
from shared.token import Token
from schemas.auth_schemas import (
    UserSignUpRequest,
    UserSignInRequest,
    TokenResponse
)

router = APIRouter()


@router.post("/sign_up", response_model=None, status_code=201)
async def sign_up(
    request: UserSignUpRequest,
    db: Session = Depends(get_db)
):
    """
    Регистрация нового пользователя
    
    Создает нового пользователя с ролью "user"
    """
    try:
        register_user(request, db)
        return Response(status_code=201)
    except Exception as e:
        print(e)
        raise HTTPException(status_code=400, detail=str(e)) from e


@router.post("/sign_in", response_model=TokenResponse)
async def sign_in(
    request: UserSignInRequest,
    db: Session = Depends(get_db)
):
    """
    Вход пользователя
    
    Возвращает JWT токен для доступа к защищенным endpoints
    """
    user = UserRepository.get_by_email(db, request.email)

    if user and user.check_password(request.password):
        token = Token.generate_and_sign(user_id=str(user.id))
        return TokenResponse(access_token=token)

    raise HTTPException(status_code=401, detail="Incorrect email or password")
