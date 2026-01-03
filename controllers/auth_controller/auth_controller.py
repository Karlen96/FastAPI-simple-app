"""
Контроллер для аутентификации

Обрабатывает регистрацию и вход пользователей
"""
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from fastapi import APIRouter, Depends, Response, HTTPException
from database import get_db
from repositories.user_repository.user_repository import UserRepository
from models.user.user import User
from shared.token import Token
from shared.transaction_manager import TransactionManager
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
    transaction_manager = TransactionManager(db)
    
    try:
        with transaction_manager.transaction() as session:
            # Проверяем, не существует ли уже пользователь с таким email
            existing_user = UserRepository.get_by_email(session, request.email)
            if existing_user:
                raise HTTPException(
                    status_code=400,
                    detail="User with this email already exists"
                )
            
            # Создаем нового пользователя
            new_user = User(email=request.email, password=request.password, role="user")
            session.add(new_user)
            
        return Response(status_code=201)
    except IntegrityError:
        raise HTTPException(
            status_code=400,
            detail="User with this email already exists"
        )
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error in sign_up: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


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
    
    if not user:
        raise HTTPException(
            status_code=401,
            detail="Incorrect email or password"
        )
    
    if not user.check_password(request.password):
        raise HTTPException(
            status_code=401,
            detail="Incorrect email or password"
        )
    
    token = Token.generate_and_sign(user_id=str(user.id))
    return TokenResponse(access_token=token)
