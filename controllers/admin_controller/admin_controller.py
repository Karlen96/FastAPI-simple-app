"""
Контроллер для администратора

Доступен только для пользователей с ролью "admin"
- Создание администратора
- CRUD операции с задачами
"""
"""
Контроллер для администратора

Доступен только для пользователей с ролью "admin"
- Создание администратора
- CRUD операции с задачами
"""
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from fastapi.responses import JSONResponse
from pydantic import ValidationError
import bcrypt
import json
from typing import Optional

from database import get_db
from repositories.user_repository.user_repository import UserRepository
from repositories.task_repository.task_repository import TaskRepository
from models.user.user import User
from shared.auth import get_current_admin
from shared.transaction_manager import TransactionManager
from shared.file_utils import ensure_task_images_dir, save_image_file, delete_image_file
from schemas.auth_schemas import CreateAdminRequest
from schemas.task_schemas import (
    CreateTaskRequest,
    UpdateTaskRequest,
    TaskResponse,
    TaskTranslationResponse
)

router = APIRouter()


# ========== СОЗДАНИЕ АДМИНИСТРАТОРА ==========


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


@router.post("/tasks", response_model=TaskResponse)
async def create_task(
    request_body: str = Form(
        ...,
        description="JSON строка с переводами. Пример: {\"translations\":[{\"language\":\"hy\",\"question\":\"Հարց\"}]}",
        example='{"translations":[{"language":"hy","question":"Հայերեն հարց"},{"language":"ru","question":"Русский вопрос"}]}'
    ),
    image: Optional[UploadFile] = File(None),
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Создает новую задачу с переводами
    
    **Параметры:**
    - **request_body**: JSON строка с переводами (обязательно)
      - Поле `translations`: массив переводов (обязательно)
      - Минимум один перевод на языке 'hy' обязателен
      - Поддерживаемые языки: hy (армянский), ru (русский), en (английский)
    - **image**: Файл изображения (опционально)
      - Поддерживаемые форматы: jpg, jpeg, png, gif и др.
      - Изображение сохраняется в папку task_images/
      - В БД сохраняется только имя файла
    
    **Пример JSON для request_body:**
    ```json
    {
        "translations": [
            {"language": "hy", "question": "Հայերեն հարց"},
            {"language": "ru", "question": "Русский вопрос"},
            {"language": "en", "question": "English question"}
        ]
    }
    ```
    
    **Пример curl:**
    ```bash
    curl -X POST 'http://127.0.0.1:8000/admin/tasks' \\
      -H 'Authorization: Bearer TOKEN' \\
      -F 'request_body={"translations":[{"language":"hy","question":"Հարց"}]}' \\
      -F 'image=@file.jpg'
    ```
    """
    # Парсим и валидируем JSON через Pydantic модель
    try:
        request_data = json.loads(request_body)
        request = CreateTaskRequest(**request_data)
    except json.JSONDecodeError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid JSON format for request_body"
        )
    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Validation error: {e}"
        )
    
    # Проверяем, что есть перевод на hy (обязательный)
    hy_translation = next((t for t in request.translations if t.language == "hy"), None)
    if not hy_translation:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Translation for 'hy' language is required"
        )
    
    # Сохраняем изображение если оно есть
    image_filename = None
    if image:
        ensure_task_images_dir()
        image_filename = save_image_file(image)
    
    transaction_manager = TransactionManager(db)
    
    try:
        with transaction_manager.transaction() as session:
            # Создаем задачу (сохраняем только имя файла)
            task = TaskRepository.create(session, image_filename)
            
            # Добавляем переводы
            for translation in request.translations:
                TaskRepository.add_translation(
                    session,
                    task.id,
                    translation.language,
                    translation.question
                )
            
            session.refresh(task)
            return TaskResponse(
                id=task.id,
                image_path=task.image_path,
                created_at=task.created_at.isoformat() if task.created_at else None,
                translations=[
                    TaskTranslationResponse(
                        language=t.language,
                        question=t.question
                    )
                    for t in task.translations
                ]
            )
    except Exception as e:
        # Если произошла ошибка и файл был сохранен - удаляем его
        if image_filename:
            delete_image_file(image_filename)
        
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


@router.get("/tasks/{task_id}", response_model=TaskResponse)
async def get_task(
    task_id: str,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Получает задачу по ID
    
    Возвращает задачу со всеми переводами
    """
    task = TaskRepository.get_by_id(db, task_id)
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    return TaskResponse(
        id=task.id,
        image_path=task.image_path,
        created_at=task.created_at.isoformat() if task.created_at else None,
        translations=[
            TaskTranslationResponse(
                language=t.language,
                question=t.question
            )
            for t in task.translations
        ]
    )


@router.put("/tasks/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: str,
    request_body: Optional[str] = Form(
        None,
        description="JSON строка с переводами (опционально). Если указано - заменит все существующие переводы",
        example='{"translations":[{"language":"hy","question":"Նոր հայերեն հարց"}]}'
    ),
    image: Optional[UploadFile] = File(None),
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Обновляет задачу
    
    **Параметры:**
    - **request_body**: JSON строка с переводами (опционально)
      - Поле `translations`: массив переводов (опционально)
      - Если указано - заменит все существующие переводы
      - Если не указано - переводы останутся без изменений
    - **image**: Новый файл изображения (опционально)
      - Если указан - заменит старое изображение
      - Старое изображение будет удалено
    
    **Пример JSON для request_body:**
    ```json
    {
        "translations": [
            {"language": "hy", "question": "Նոր հայերեն հարց"},
            {"language": "ru", "question": "Новый русский вопрос"}
        ]
    }
    ```
    """
    # Парсим и валидируем JSON через Pydantic модель (если указано)
    request = None
    if request_body:
        try:
            request_data = json.loads(request_body)
            request = UpdateTaskRequest(**request_data)
        except json.JSONDecodeError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid JSON format for request_body"
            )
        except ValidationError as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Validation error: {e}"
            )
    
    transaction_manager = TransactionManager(db)
    old_image_filename = None
    new_image_filename = None
    
    try:
        with transaction_manager.transaction() as session:
            # Получаем задачу из session
            updated_task = TaskRepository.get_by_id(session, task_id)
            
            if not updated_task:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Task not found"
                )
            
            # Сохраняем имя старого файла для возможного удаления
            old_image_filename = updated_task.image_path
            
            # Обновляем изображение если новое загружено
            if image:
                ensure_task_images_dir()
                new_image_filename = save_image_file(image)
                updated_task.image_path = new_image_filename
                
                # Удаляем старое изображение
                if old_image_filename:
                    delete_image_file(old_image_filename)
            
            # Обновляем переводы
            if request and request.translations:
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
            return TaskResponse(
                id=updated_task.id,
                image_path=updated_task.image_path,
                created_at=updated_task.created_at.isoformat() if updated_task.created_at else None,
                translations=[
                    TaskTranslationResponse(
                        language=t.language,
                        question=t.question
                    )
                    for t in updated_task.translations
                ]
            )
    except HTTPException:
        # Если произошла ошибка и новый файл был сохранен - удаляем его
        if new_image_filename:
            delete_image_file(new_image_filename)
        raise
    except Exception as e:
        # Если произошла ошибка и новый файл был сохранен - удаляем его
        if new_image_filename:
            delete_image_file(new_image_filename)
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
    """Удаляет задачу и связанное изображение"""
    # Получаем задачу перед удалением
    task = TaskRepository.get_by_id(db, task_id)
    
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    # Сохраняем имя файла для удаления
    image_filename = task.image_path
    
    # Удаляем задачу из БД
    success = TaskRepository.delete(db, task_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )
    
    # Удаляем файл изображения если он есть
    if image_filename:
        delete_image_file(image_filename)
    
    return {"message": "Task deleted successfully"}

