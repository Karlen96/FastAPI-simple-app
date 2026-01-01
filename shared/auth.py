"""
Утилиты для аутентификации и авторизации

Функции для проверки токенов и ролей пользователей
"""
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from database import get_db
from repositories.user_repository.user_repository import UserRepository
from shared.token import Token

security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """
    Получает текущего пользователя из JWT токена
    
    Использование:
        @router.get("/protected")
        def protected_route(current_user: User = Depends(get_current_user)):
            return {"user_id": current_user.id}
    """
    token = credentials.credentials
    payload = Token.verify_token(token)
    
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )
    
    user_id = payload.get("user_id")
    user = UserRepository.get_by_id(db, user_id)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    
    return user


def get_current_admin(
    current_user = Depends(get_current_user)
):
    """
    Проверяет, что текущий пользователь - администратор
    
    Использование:
        @router.post("/admin/endpoint")
        def admin_endpoint(admin: User = Depends(get_current_admin)):
            # Только админы могут использовать этот endpoint
    """
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return current_user

