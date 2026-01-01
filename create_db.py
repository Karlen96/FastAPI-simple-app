"""
Управление базой данных PostgreSQL

ПРОСТОЕ ОБЪЯСНЕНИЕ:
1. База данных (БД) - это контейнер для таблиц (как папка для файлов)
2. Таблицы - это структура для хранения данных (например, таблица "users")
3. Модели в models/ - это описание таблиц на Python

КАК РАБОТАЕТ ОБНОВЛЕНИЕ:
- Если вы изменили модель (добавили поле, новую таблицу):
  * SQLAlchemy НЕ обновляет существующие таблицы автоматически!
  * Используйте recreate_tables() чтобы пересоздать таблицы (данные удалятся!)
  * Или вручную измените таблицу через SQL

В РАЗРАБОТКЕ:
- Используйте recreate_tables() - быстро, но удаляет все данные
- В продакшене используйте миграции (Alembic) - сохраняет данные
"""
from sqlalchemy import create_engine, text
from config import DATABASE_NAME, DB_USER, DATABASE_HOST, DATABASE_PORT, DATABASE_PASSWORD


def get_postgres_server_url() -> str:
    """
    Получает URL для подключения к серверу PostgreSQL (без указания базы данных)
    Нужно для создания/удаления базы данных
    """
    if DATABASE_PASSWORD:
        return f"postgresql+psycopg://{DB_USER}:{DATABASE_PASSWORD}@{DATABASE_HOST}:{DATABASE_PORT}/postgres"
    else:
        return f"postgresql+psycopg://{DB_USER}@{DATABASE_HOST}:{DATABASE_PORT}/postgres"


def create_database():
    """
    Создает базу данных, если её еще нет
    
    Использование:
        python create_db.py
        или
        from create_db import create_database
        create_database()
    """
    print(f"Создание базы данных '{DATABASE_NAME}'...")
    
    try:
        # Подключаемся к серверу PostgreSQL (к базе 'postgres')
        server_url = get_postgres_server_url()
        engine = create_engine(
            server_url,
            isolation_level="AUTOCOMMIT",  # Автокоммит для создания БД
            connect_args={"connect_timeout": 5}
        )
        
        with engine.connect() as connection:
            # Проверяем, существует ли база данных
            result = connection.execute(
                text(f"SELECT 1 FROM pg_database WHERE datname = '{DATABASE_NAME}'")
            )
            exists = result.fetchone() is not None
            
            if exists:
                print(f"✓ База данных '{DATABASE_NAME}' уже существует")
            else:
                # Создаем базу данных
                connection.execute(text(f"CREATE DATABASE {DATABASE_NAME}"))
                print(f"✓ База данных '{DATABASE_NAME}' успешно создана!")
                
    except Exception as e:
        print(f"✗ Ошибка при создании базы данных: {e}")
        print("\nПроверьте:")
        print("1. PostgreSQL запущен? (brew services start postgresql@14)")
        print("2. Пользователь существует? (создайте: createuser -s postgres)")
        print("3. Правильные настройки в config.py?")
        raise


def drop_database():
    """
    Удаляет базу данных (ОСТОРОЖНО! Все данные будут удалены!)
    
    Использование:
        from create_db import drop_database
        drop_database()
    """
    print(f"Удаление базы данных '{DATABASE_NAME}'...")
    
    try:
        server_url = get_postgres_server_url()
        engine = create_engine(
            server_url,
            isolation_level="AUTOCOMMIT",
            connect_args={"connect_timeout": 5}
        )
        
        with engine.connect() as connection:
            # Завершаем все активные подключения к базе данных
            connection.execute(text(f"""
                SELECT pg_terminate_backend(pg_stat_activity.pid)
                FROM pg_stat_activity
                WHERE pg_stat_activity.datname = '{DATABASE_NAME}'
                AND pid <> pg_backend_pid();
            """))
            
            # Удаляем базу данных
            connection.execute(text(f"DROP DATABASE IF EXISTS {DATABASE_NAME}"))
            print(f"✓ База данных '{DATABASE_NAME}' удалена")
            
    except Exception as e:
        print(f"✗ Ошибка при удалении базы данных: {e}")
        raise


def create_tables():
    """
    Создает все таблицы в базе данных на основе моделей
    
    ВАЖНО: Если таблицы уже существуют - ничего не произойдет!
    Если вы изменили модель (добавили поле) - используйте recreate_tables()
    """
    from database import Base, engine
    
    print("Создание таблиц...")
    try:
        Base.metadata.create_all(bind=engine)
        print("✓ Все таблицы готовы!")
    except Exception as e:
        print(f"✗ Ошибка: {e}")
        raise


def add_role_column_if_not_exists():
    """
    Добавляет колонку 'role' в таблицу users, если её нет
    
    Безопасный способ обновить таблицу без потери данных
    """
    from database import engine
    from sqlalchemy import text
    
    print("Проверка колонки 'role' в таблице users...")
    try:
        with engine.connect() as connection:
            # Проверяем, существует ли колонка role
            result = connection.execute(text("""
                SELECT column_name 
                FROM information_schema.columns 
                WHERE table_name='users' AND column_name='role'
            """))
            
            if result.fetchone() is None:
                # Колонки нет - добавляем её
                print("  Колонка 'role' не найдена, добавляем...")
                connection.execute(text("""
                    ALTER TABLE users 
                    ADD COLUMN role VARCHAR NOT NULL DEFAULT 'user'
                """))
                connection.commit()
                print("✓ Колонка 'role' успешно добавлена!")
            else:
                print("✓ Колонка 'role' уже существует")
    except Exception as e:
        print(f"✗ Ошибка при добавлении колонки: {e}")
        raise


def recreate_tables():
    """
    ПЕРЕСОЗДАЕТ все таблицы (удаляет старые и создает новые)
    
    ⚠️ ВНИМАНИЕ: Все данные будут удалены!
    
    Используйте это когда:
    - Добавили новое поле в модель
    - Создали новую модель (таблицу)
    - Изменили структуру таблицы
    
    Пример:
        from create_db import recreate_tables
        recreate_tables()
    """
    from database import Base, engine
    
    print("⚠ Пересоздание таблиц (все данные будут удалены!)...")
    try:
        # Удаляем все таблицы
        Base.metadata.drop_all(bind=engine)
        print("✓ Старые таблицы удалены")
        
        # Создаем таблицы заново
        Base.metadata.create_all(bind=engine)
        print("✓ Новые таблицы созданы!")
        print("  Теперь структура таблиц соответствует вашим моделям")
    except Exception as e:
        print(f"✗ Ошибка: {e}")
        raise


def drop_tables():
    """
    Удаляет все таблицы (ОСТОРОЖНО! Все данные будут удалены!)
    """
    from database import Base, engine
    
    print("Удаление всех таблиц...")
    try:
        Base.metadata.drop_all(bind=engine)
        print("✓ Все таблицы удалены!")
    except Exception as e:
        print(f"✗ Ошибка: {e}")
        raise


# Если запускаем файл напрямую - создаем базу данных
if __name__ == "__main__":
    create_database()
    print("\n✓ База данных готова!")
    print("\nТеперь таблицы создадутся автоматически при запуске приложения")
    print("Или создайте вручную: python -c 'from create_db import create_tables; create_tables()'")
