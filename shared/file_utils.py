"""
Утилиты для работы с файлами

Функции для сохранения и удаления файлов изображений
"""
import os
import shutil
from datetime import datetime
from fastapi import UploadFile
from config import TASK_IMAGES_DIR


def ensure_task_images_dir():
    """Создает папку task_images если её нет"""
    if not os.path.exists(TASK_IMAGES_DIR):
        os.makedirs(TASK_IMAGES_DIR)
        print(f"✓ Создана папка '{TASK_IMAGES_DIR}'")


def save_image_file(file: UploadFile) -> str:
    """
    Сохраняет загруженное изображение и возвращает имя файла
    
    Имя файла: timestamp в миллисекундах + расширение оригинала
    
    Args:
        file: Загруженный файл
        
    Returns:
        Имя файла (без пути)
    """
    # Получаем расширение файла
    file_extension = os.path.splitext(file.filename)[1] or ".jpg"
    
    # Генерируем имя файла: timestamp в миллисекундах + расширение
    timestamp_ms = int(datetime.now().timestamp() * 1000)
    filename = f"{timestamp_ms}{file_extension}"
    
    # Полный путь к файлу
    file_path = os.path.join(TASK_IMAGES_DIR, filename)
    
    # Сохраняем файл
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Возвращаем только имя файла (без пути)
    return filename


def delete_image_file(filename: str) -> bool:
    """
    Удаляет файл изображения
    
    Args:
        filename: Имя файла для удаления
        
    Returns:
        True если файл удален, False если файл не найден
    """
    if not filename:
        return False
    
    try:
        file_path = os.path.join(TASK_IMAGES_DIR, filename)
        if os.path.exists(file_path):
            os.remove(file_path)
            return True
    except Exception as e:
        print(f"⚠ Ошибка при удалении файла {filename}: {e}")
    
    return False

