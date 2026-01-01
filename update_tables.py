"""
Простой скрипт для обновления структуры таблиц

Использование:
    python update_tables.py

⚠️ ВНИМАНИЕ: Это удалит все данные из таблиц и пересоздаст их!
Используйте только в разработке!
"""
from create_db import recreate_tables, add_role_column_if_not_exists

if __name__ == "__main__":
    recreate_tables()
