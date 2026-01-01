"""
Middleware для статических файлов (CSS, JS, изображения и т.д.)

Подключает папку static/ для раздачи статических файлов через /static URL
"""
import os
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles


def add(app: FastAPI):
    """
    Подключает статические файлы, если папка static существует
    """
    static_dir = "static"
    
    # Проверяем, существует ли папка static
    if os.path.exists(static_dir) and os.path.isdir(static_dir):
        app.mount("/static", StaticFiles(directory=static_dir), name="static")
        print(f"✓ Статические файлы подключены из папки '{static_dir}'")
    else:
        # Если папки нет - просто пропускаем (не критично)
        print(f"⚠ Папка '{static_dir}' не найдена. Статические файлы не подключены.")
        print(f"  Создайте папку '{static_dir}' если хотите раздавать статические файлы")