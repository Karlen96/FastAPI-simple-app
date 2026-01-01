"""
Работа с JWT токенами

JWT (JSON Web Token) - это способ безопасной передачи информации между клиентом и сервером.
Токен содержит данные пользователя и подписан секретным ключом.
"""
from datetime import datetime, timedelta, timezone
import jwt
from config import SECRET_KEY


class Token:
    """
    Класс для работы с JWT токенами
    
    Использование:
        # Создать токен
        token = Token.generate_and_sign(user_id="123")
        
        # Проверить токен
        payload = Token.verify_token(token)
        if payload:
            user_id = payload["user_id"]
    """
    
    @staticmethod
    def generate_and_sign(user_id: str) -> str:
        """
        Создает и подписывает JWT токен
        
        Args:
            user_id: ID пользователя для включения в токен
            
        Returns:
            Строка с JWT токеном
        """
        expire = datetime.now(timezone.utc) + timedelta(days=1)  # Токен действителен 1 день
        payload = {"user_id": user_id, "exp": expire}
        return jwt.encode(payload, SECRET_KEY, algorithm="HS256")

    @staticmethod
    def verify_token(token: str):
        """
        Проверяет и декодирует JWT токен
        
        Args:
            token: JWT токен для проверки
            
        Returns:
            Словарь с данными из токена или None если токен невалидный
        """
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
            return payload
        except jwt.ExpiredSignatureError:
            # Токен истек
            return None
        except jwt.InvalidTokenError:
            # Токен невалидный
            return None
