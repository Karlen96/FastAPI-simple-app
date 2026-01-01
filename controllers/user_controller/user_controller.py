"""
Контроллер для обычных пользователей

Доступен для всех авторизованных пользователей
- Получение списка задач
"""
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends
from database import get_db
from repositories.task_repository.task_repository import TaskRepository
from models.user.user import User
from shared.auth import get_current_user

router = APIRouter()


@router.get("/tasks")
async def get_tasks(
    language: str = "hy",  # Язык по умолчанию - армянский
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Получает список всех задач с переводами на указанный язык
    
    Параметры:
    - language: язык для переводов (hy, ru, en). По умолчанию "hy"
    
    Возвращает задачи с переводами на выбранный язык.
    Если перевода на выбранный язык нет, используется hy (обязательный).
    """
    tasks = TaskRepository.get_all(db)
    
    result = []
    for task in tasks:
        # Ищем перевод на запрошенный язык
        translation = next(
            (t for t in task.translations if t.language == language),
            None
        )
        
        # Если перевода нет, используем hy (обязательный)
        if not translation:
            translation = next(
                (t for t in task.translations if t.language == "hy"),
                None
            )
        
        if translation:
            result.append({
                "id": task.id,
                "image_path": task.image_path,
                "question": translation.question,
                "language": translation.language
            })
    
    return {
        "tasks": result,
        "total": len(result)
    }

