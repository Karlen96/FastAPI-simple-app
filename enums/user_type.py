"""
Enum для ролей пользователей
"""
from enum import Enum

class UserRole(str, Enum):
    """Роли пользователей"""
    ADMIN = "admin"  # Администратор
    USER = "user"    # Обычный пользователь
