"""
Главный файл FastAPI приложения

АВТОМАТИЧЕСКАЯ НАСТРОЙКА БД:
1. При запуске автоматически создается база данных (если не существует)
2. Автоматически создаются все таблицы на основе моделей
3. Если вы изменили модель - используйте recreate_tables() из create_db.py
"""
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from database import Base, engine
from controllers.auth_controller import auth_controller
from controllers.admin_controller import admin_controller
from controllers.user_controller import user_controller
from middlewares import cors_middleware
from middlewares import static_middleware
from create_db import create_database
from config import TASK_IMAGES_DIR, TASK_IMAGES_URL_PREFIX
import os

# Импортируем модели для автоматического создания таблиц
from models.user.user import User
from models.task.task import Task, TaskTranslation

# Создаем FastAPI приложение
app = FastAPI(
    title="FastAPI Backend",
    description="Простое FastAPI приложение с PostgreSQL",
    version="1.0.0"
)

# Подключаем middleware
cors_middleware.add(app)
static_middleware.add(app)

# Подключаем статические файлы для изображений задач
if os.path.exists(TASK_IMAGES_DIR):
    app.mount(TASK_IMAGES_URL_PREFIX, StaticFiles(directory=TASK_IMAGES_DIR), name="task_images")
    print(f"✓ Изображения задач доступны по {TASK_IMAGES_URL_PREFIX}/")

# АВТОМАТИЧЕСКОЕ СОЗДАНИЕ БАЗЫ ДАННЫХ И ТАБЛИЦ
print("\n🔧 Настройка базы данных...")

# В Docker база данных уже создана через docker-compose
# Локально можно создать через create_database()
import os
if os.getenv("DATABASE_HOST") != "db":  # Не в Docker
    try:
        create_database()
    except Exception as e:
        print(f"⚠ Не удалось создать БД: {e}")
        print("   Продолжаем работу...")

# Ожидание готовности БД (особенно важно в Docker)
import time
max_retries = 10
retry_count = 0
while retry_count < max_retries:
    try:
        Base.metadata.create_all(bind=engine)
        print("✓ Таблицы готовы")
        break
    except Exception as e:
        retry_count += 1
        if retry_count < max_retries:
            print(f"⚠ Попытка подключения {retry_count}/{max_retries}...")
            time.sleep(2)
        else:
            print(f"⚠ Не удалось создать таблицы: {e}")
            print("   Проверьте подключение к PostgreSQL")

print("✓ Приложение готово к работе!\n")

# Подключаем роутеры (API endpoints)
app.include_router(auth_controller.router, prefix="/auth", tags=["auth"])
app.include_router(admin_controller.router, prefix="/admin", tags=["admin"])
app.include_router(user_controller.router, prefix="/user", tags=["user"])


# Простой endpoint для проверки работы
@app.get("/")
def read_root():
    """Главная страница API"""
    return {
        "message": "FastAPI Backend работает!",
        "docs": "/docs",
        "auth": "/auth"
    }
