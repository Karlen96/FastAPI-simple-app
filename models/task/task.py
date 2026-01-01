"""
Модель задачи (Task)

Задача может иметь переводы на разные языки через TaskTranslation
"""
import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from database import Base


class Task(Base):
    """
    Модель задачи
    
    Поля:
    - id: уникальный идентификатор
    - image_path: путь к изображению (опционально)
    - created_at: дата создания
    """
    __tablename__ = "tasks"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    image_path = Column(String, nullable=True)  # Опциональное поле
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    
    # Связь с переводами (один ко многим)
    translations = relationship("TaskTranslation", back_populates="task", cascade="all, delete-orphan")

    def __init__(self, image_path: str = None):
        self.id = str(uuid.uuid4())
        self.image_path = image_path


class TaskTranslation(Base):
    """
    Модель перевода задачи
    
    Каждая задача может иметь переводы на разные языки:
    - hy (армянский) - обязательный
    - ru (русский) - опциональный
    - en (английский) - опциональный
    
    Поля:
    - id: уникальный идентификатор
    - task_id: ID задачи
    - language: язык (hy, ru, en)
    - question: текст вопроса (обязательное для hy)
    """
    __tablename__ = "task_translations"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    task_id = Column(String, ForeignKey("tasks.id", ondelete="CASCADE"), nullable=False)
    language = Column(String, nullable=False)  # hy, ru, en
    question = Column(String, nullable=False)  # Текст вопроса
    
    # Связь с задачей
    task = relationship("Task", back_populates="translations")

    def __init__(self, task_id: str, language: str, question: str):
        self.id = str(uuid.uuid4())
        self.task_id = task_id
        self.language = language
        self.question = question

