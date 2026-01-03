"""
Конфигурация приложения

Все константы и настройки приложения находятся здесь.
Измените значения под вашу систему.
"""
from getpass import getuser

# ========== БАЗА ДАННЫХ ==========
# Получаем имя текущего пользователя системы (для macOS/Linux)
DB_USER = getuser()  # Можно изменить на "postgres" или другое имя пользователя

# Настройки базы данных
DATABASE_NAME = "example_db"  # Имя вашей базы данных
DATABASE_HOST = "localhost"   # Адрес PostgreSQL сервера
DATABASE_PORT = 5432          # Порт PostgreSQL
DATABASE_PASSWORD = ""        # Пароль (если нужен, укажите здесь)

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
