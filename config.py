"""
Конфигурация приложения

Все константы и настройки приложения находятся здесь.
Измените значения под вашу систему.

Поддерживает работу как локально, так и в Docker через переменные окружения.
"""
from getpass import getuser
import os

# ========== БАЗА ДАННЫХ ==========
# Если DATABASE_URL задан через переменную окружения (Docker) - используем его
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    # Локальная конфигурация (если не в Docker)
    # Получаем имя текущего пользователя системы (для macOS/Linux)
    DB_USER = os.getenv("DB_USER", getuser())  # Можно задать через переменную окружения
    
    # Настройки базы данных
    DATABASE_NAME = os.getenv("DATABASE_NAME", "example_db")
    DATABASE_HOST = os.getenv("DATABASE_HOST", "localhost")  # В Docker будет "postgres_db"
    DATABASE_PORT = int(os.getenv("DATABASE_PORT", "5432"))
    DATABASE_PASSWORD = os.getenv("DATABASE_PASSWORD", "")
    
    # Формируем URL для подключения к базе данных
    # Формат: postgresql+psycopg://пользователь:пароль@хост:порт/база_данных
    if DATABASE_PASSWORD:
        DATABASE_URL = f"postgresql+psycopg://{DB_USER}:{DATABASE_PASSWORD}@{DATABASE_HOST}:{DATABASE_PORT}/{DATABASE_NAME}"
    else:
        DATABASE_URL = f"postgresql+psycopg://{DB_USER}@{DATABASE_HOST}:{DATABASE_PORT}/{DATABASE_NAME}"

# ========== БЕЗОПАСНОСТЬ ==========
# Секретный ключ для JWT токенов (измените на свой!)
SECRET_KEY = "your-secret-key-change-this-in-production"

# ========== ФАЙЛЫ И ПАПКИ ==========
# Папка для хранения изображений задач
TASK_IMAGES_DIR = "task_images"

# URL префикс для доступа к изображениям
TASK_IMAGES_URL_PREFIX = "/task_images"
