"""
Простой скрипт для обновления структуры таблиц

Использование:
    python update_tables.py

⚠️ ВНИМАНИЕ: Это удалит все данные из таблиц и пересоздаст их!
Используйте только в разработке!
"""
from create_db import recreate_tables

if __name__ == "__main__":
    recreate_tables()
