"""
Схемы для аутентификации
"""
from pydantic import BaseModel, EmailStr


class UserSignUpRequest(BaseModel):
    """Схема для регистрации пользователя"""
    email: EmailStr
    password: str


class UserSignInRequest(BaseModel):
    """Схема для входа пользователя"""
    email: EmailStr
    password: str


class CreateAdminRequest(BaseModel):
    """Схема для создания администратора"""
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """Схема ответа с токеном"""
    access_token: str

    class Config:
        json_schema_extra = {
            "example": {
                "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
            }
        }
