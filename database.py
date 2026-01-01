"""
Настройка подключения к базе данных PostgreSQL

КАК ЭТО РАБОТАЕТ:
1. engine - подключение к базе данных
2. Base - базовый класс для всех моделей (таблиц)
3. Когда вы создаете модель (например, User), она наследуется от Base
4. SQLAlchemy автоматически видит все модели и может создать таблицы

ОБНОВЛЕНИЕ ТАБЛИЦ:
- Если вы добавили новое поле в модель - таблица НЕ обновится автоматически!
- Для обновления используйте функцию update_tables() из create_db.py
- Или пересоздайте таблицы (все данные удалятся!): recreate_tables()
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from config import DATABASE_URL

# Создаем engine - это подключение к базе данных
engine = create_engine(
    DATABASE_URL,
    echo=True,  # Показывает все SQL запросы в консоли (удобно для отладки)
)

# SessionLocal - фабрика для создания сессий базы данных
# Сессия нужна для выполнения запросов к БД
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

# Base - базовый класс для всех моделей (таблиц)
# ВСЕ модели должны наследоваться от Base!
# Пример: class User(Base): ...
Base = declarative_base()


def get_db():
    """
    Функция для получения сессии базы данных в FastAPI
    
    Использование:
        @app.get("/users")
        def get_users(db: Session = Depends(get_db)):
            # Используем db для запросов к БД
            users = db.query(User).all()
            return users
    """
    db = SessionLocal()
    try:
        yield db  # Возвращаем сессию
    finally:
        db.close()  # Закрываем сессию после использования
