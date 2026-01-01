"""
Контроллер для администратора

Доступен только для пользователей с ролью "admin"
- Создание администратора
- CRUD операции с задачами
"""
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr
import bcrypt
from database import get_db
from repositories.user_repository.user_repository import UserRepository
from repositories.task_repository.task_repository import TaskRepository
from models.user.user import User
from shared.auth import get_current_admin
from shared.transaction_manager import TransactionManager

router = APIRouter()


# ========== СОЗДАНИЕ АДМИНИСТРАТОРА ==========

class CreateAdminRequest(BaseModel):
    email: EmailStr
    password: str


@router.post("/create_admin")
async def create_admin(
    request: CreateAdminRequest,
    db: Session = Depends(get_db)
):
    """
    Создает или обновляет администратора
    
    - Если администратор с таким email уже существует - обновляет его пароль и делает админом
    - Если пользователь существует, но не админ - делает его админом и обновляет пароль
    - Если пользователя нет - создает нового администратора
    
    Доступно без авторизации (для первого админа)
    """
    try:
        # Проверяем, существует ли уже пользователь с таким email
        existing_user = UserRepository.get_by_email(db, request.email)
        
        if existing_user:
            # Пользователь существует - обновляем его данные
            existing_user.role = "admin"  # Делаем админом (если еще не админ)
            existing_user.hashed_password = bcrypt.hashpw(
                request.password.encode(), 
                bcrypt.gensalt()
            ).decode()  # Обновляем пароль
            
            db.commit()
            db.refresh(existing_user)
            
            return {
                "message": "Admin updated successfully",
                "admin_id": existing_user.id,
                "email": existing_user.email
            }
        else:
            # Пользователя нет - создаем нового администратора
            admin = User(email=request.email, password=request.password, role="admin")
            db.add(admin)
            db.commit()
            db.refresh(admin)
            
            return {
                "message": "Admin created successfully",
                "admin_id": admin.id,
                "email": admin.email
            }
    except HTTPException:
        raise
    except Exception as e:
        # Логируем ошибку для отладки
        print(f"Error creating/updating admin: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Internal server error: {str(e)}"
        )


# ========== CRUD ДЛЯ ЗАДАЧ ==========

class TaskTranslationRequest(BaseModel):
    language: str  # hy, ru, en
    question: str


class CreateTaskRequest(BaseModel):
    image_path: str = None
    translations: list[TaskTranslationRequest]  # Минимум один перевод (hy обязателен)


@router.post("/tasks")
async def create_task(
    request: CreateTaskRequest,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Создает новую задачу с переводами"""
    
    # Проверяем, что есть перевод на hy (обязательный)
    hy_translation = next((t for t in request.translations if t.language == "hy"), None)
    if not hy_translation:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Translation for 'hy' language is required"
        )
    
    transaction_manager = TransactionManager(db)
    
    try:
        with transaction_manager.transaction() as session:
            # Создаем задачу
            task = TaskRepository.create(session, request.image_path)
            
            # Добавляем переводы
            for translation in request.translations:
                TaskRepository.add_translation(
                    session,
                    task.id,
                    translation.language,
                    translation.question
                )
            
            session.refresh(task)
            return {
                "id": task.id,
                "image_path": task.image_path,
                "translations": [
                    {
                        "language": t.language,
                        "question": t.question
                    }
                    for t in task.translations
                ]
            }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/tasks")
async def get_all_tasks(
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Получает все задачи"""
    tasks = TaskRepository.get_all(db)
    
    return [
        {
            "id": task.id,
            "image_path": task.image_path,
            "created_at": task.created_at.isoformat(),
            "translations": [
                {
                    "language": t.language,
                    "question": t.question
                }
                for t in task.translations
            ]
        }
        for task in tasks
    ]


@router.get("/tasks/{task_id}")
async def get_task(
    task_id: str,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Получает задачу по ID"""
    task = TaskRepository.get_by_id(db, task_id)
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    return {
        "id": task.id,
        "image_path": task.image_path,
        "created_at": task.created_at.isoformat(),
        "translations": [
            {
                "language": t.language,
                "question": t.question
            }
            for t in task.translations
        ]
    }


class UpdateTaskRequest(BaseModel):
    image_path: str = None
    translations: list[TaskTranslationRequest] = None


@router.put("/tasks/{task_id}")
async def update_task(
    task_id: str,
    request: UpdateTaskRequest,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Обновляет задачу"""
    transaction_manager = TransactionManager(db)
    
    try:
        with transaction_manager.transaction() as session:
            # Получаем задачу из session
            updated_task = TaskRepository.get_by_id(session, task_id)
            
            if not updated_task:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Task not found"
                )
            
            # Обновляем задачу
            if request.image_path is not None:
                updated_task.image_path = request.image_path
            
            # Обновляем переводы
            if request.translations:
                # Удаляем старые переводы
                for translation in list(updated_task.translations):
                    TaskRepository.delete_translation(session, task_id, translation.language)
                
                # Добавляем новые переводы
                for translation in request.translations:
                    TaskRepository.add_translation(
                        session,
                        task_id,
                        translation.language,
                        translation.question
                    )
            
            session.refresh(updated_task)
            return {
                "id": updated_task.id,
                "image_path": updated_task.image_path,
                "translations": [
                    {
                        "language": t.language,
                        "question": t.question
                    }
                    for t in updated_task.translations
                ]
            }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.delete("/tasks/{task_id}")
async def delete_task(
    task_id: str,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """Удаляет задачу"""
    success = TaskRepository.delete(db, task_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    return {"message": "Task deleted successfully"}

