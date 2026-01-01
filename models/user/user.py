"""
Модель пользователя (User)

Это модель данных, которая представляет таблицу "users" в базе данных.
Каждое поле класса = колонка в таблице.
"""
import uuid
import bcrypt
from datetime import datetime, timezone
from sqlalchemy import Column, String, Boolean, DateTime
from database import Base


class User(Base):
    """
    Модель пользователя
    
    Эта модель автоматически создаст таблицу "users" в базе данных
    со следующими колонками:
    - id: уникальный идентификатор
    - email: email пользователя (уникальный)
    - hashed_password: зашифрованный пароль
    - is_deleted: флаг удаления (мягкое удаление)
    - is_archived: флаг архивации
    - created_at: дата создания
    """
    __tablename__ = "users"  # Имя таблицы в базе данных

    # Колонки таблицы
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    email = Column(String, nullable=False, unique=True)  # Обязательное, уникальное
    hashed_password = Column(String, nullable=False)  # Обязательное
    role = Column(String, nullable=False, default="user")  # Роль: admin или user
    is_deleted = Column(Boolean, default=False)  # По умолчанию False
    is_archived = Column(Boolean, default=False)  # По умолчанию False
    created_at = Column(DateTime, default=lambda: datetime.now(
        timezone.utc), nullable=False)  # Автоматически устанавливается при создании

    def __init__(self, email: str, password: str, role: str = "user"):
        self.id = str(uuid.uuid4())
        self.email = email
        self.hashed_password = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
        self.role = role
        self.is_deleted = False
        self.is_archived = False
        self.created_at = datetime.now(timezone.utc)

    def check_password(self, password: str) -> bool:
        return bcrypt.checkpw(password.encode(), self.hashed_password.encode())

    def with_email(self, email):
        self.email = email
        return self

    def archive(self):
        self.is_archived = True
        return self

    def delete(self):
        self.is_deleted = True
        return self
