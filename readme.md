# FastAPI Backend - Простое руководство

Простой проект на FastAPI с PostgreSQL для изучения основ.

## 📁 Структура проекта

```
fastapi_backend_template/
├── main.py              # Главный файл приложения
├── config.py            # Настройки (БД, секретный ключ)
├── database.py          # Подключение к базе данных
├── create_db.py         # Управление базой данных
│
├── controllers/         # API endpoints (роутеры)
│   └── auth_controller/
│       └── auth_controller.py
│
├── models/              # Модели данных (таблицы)
│   └── user/
│       └── user.py
│
├── repositories/        # Работа с базой данных
│   └── user_repository/
│       └── user_repository.py
│
├── application/         # Бизнес-логика
│   └── register_user/
│       └── register_user_application_service.py
│
├── shared/              # Общие утилиты
│   ├── token.py         # JWT токены
│   └── transaction_manager.py
│
└── middlewares/         # Middleware (CORS, статические файлы)
    ├── cors_middleware.py
    └── static_middleware.py
```

## 🚀 Быстрый старт

### 1. Установка зависимостей

```bash
# Создать виртуальное окружение
python -m venv .venv

# Активировать (macOS/Linux)
source .venv/bin/activate

# Установить пакеты
pip install -r requirements.txt
```

### 2. Настройка PostgreSQL

**На macOS:**
```bash
# Установить PostgreSQL
brew install postgresql@14

# Запустить PostgreSQL
brew services start postgresql@14

# Создать базу данных (используется имя вашего пользователя)
createdb example_db
```

**На Linux:**
```bash
sudo apt-get install postgresql postgresql-contrib
sudo systemctl start postgresql
sudo -u postgres createdb example_db
```

### 3. Настройка config.py

Откройте `config.py` и проверьте настройки:
- `DB_USER` - имя пользователя PostgreSQL (по умолчанию - ваш системный пользователь)
- `DATABASE_NAME` - имя базы данных (по умолчанию "example_db")
- `SECRET_KEY` - секретный ключ для JWT (измените на свой!)

### 4. Запуск приложения

**ВСЁ АВТОМАТИЧЕСКИ!** Просто запустите:

```bash
uvicorn main:app --reload
```

При первом запуске:
- ✅ Автоматически создастся база данных (если не существует)
- ✅ Автоматически создадутся все таблицы на основе ваших моделей

Ничего делать вручную не нужно!

### 5. Запуск приложения

```bash
uvicorn main:app --reload
```

Откройте в браузере:
- API: http://127.0.0.1:8000
- Документация: http://127.0.0.1:8000/docs

## 📚 Изучение FastAPI по шагам

### Шаг 1: Что такое FastAPI?

FastAPI - это современный веб-фреймворк для создания API на Python. Он автоматически создает документацию API!

### Шаг 2: Основные файлы

**main.py** - точка входа приложения:
```python
app = FastAPI()  # Создаем приложение
app.include_router(...)  # Подключаем роутеры
```

**controllers/** - здесь определяются API endpoints:
```python
@router.post("/sign_up")  # POST запрос
def sign_up(...):  # Функция обработчик
    return {...}
```

**models/** - модели данных (таблицы в БД):
```python
class User(Base):
    __tablename__ = "users"
    id = Column(String, primary_key=True)
    email = Column(String)
```

### Шаг 3: Как работает запрос?

1. Клиент отправляет запрос → `main.py`
2. FastAPI находит нужный роутер → `controllers/`
3. Роутер вызывает функцию → `application/` (бизнес-логика)
4. Бизнес-логика использует → `repositories/` (работа с БД)
5. Repository работает с → `models/` (таблицы)
6. Ответ возвращается клиенту

### Шаг 4: Создание нового endpoint

1. Создайте функцию в `controllers/`:
```python
@router.get("/hello")
def hello():
    return {"message": "Hello!"}
```

2. Подключите роутер в `main.py`:
```python
app.include_router(your_router, prefix="/api")
```

## 🗄️ Работа с базой данных

### Как это работает?

**ПРОСТОЕ ОБЪЯСНЕНИЕ:**
1. **База данных** - это контейнер (как папка)
2. **Таблицы** - это структура для хранения данных (как файлы в папке)
3. **Модели** в `models/` - это описание таблиц на Python

### Автоматическое создание

При запуске приложения (`uvicorn main:app --reload`):
- ✅ База данных создается автоматически (если не существует)
- ✅ Все таблицы создаются автоматически на основе моделей

**Ничего делать вручную не нужно!**

### Что делать если изменил модель?

**Проблема:** Если вы добавили новое поле в модель, таблица НЕ обновится автоматически!

**Решение:** Пересоздайте таблицы (все данные удалятся!):

**Самый простой способ:**
```bash
python update_tables.py
```

Или через Python:
```python
from create_db import recreate_tables
recreate_tables()
```

⚠️ **ВНИМАНИЕ:** `recreate_tables()` удалит ВСЕ данные из таблиц!

### Как создать новую таблицу?

1. Создайте модель в `models/`:
```python
from database import Base
from sqlalchemy import Column, String

class Product(Base):
    __tablename__ = "products"
    id = Column(String, primary_key=True)
    name = Column(String)
```

2. Перезапустите приложение - таблица создастся автоматически!

Или используйте `recreate_tables()` если таблица не создалась.

### Полезные функции

```python
from create_db import (
    create_database,    # Создать БД
    drop_database,      # Удалить БД (ОСТОРОЖНО!)
    create_tables,      # Создать таблицы
    recreate_tables,    # Пересоздать таблицы (удалит данные!)
    drop_tables         # Удалить все таблицы (ОСТОРОЖНО!)
)
```

### Как работать с данными?

**В контроллере:**
```python
from database import get_db
from fastapi import Depends

@router.get("/users")
def get_users(db: Session = Depends(get_db)):
    # db - это сессия базы данных
    users = db.query(User).all()
    return users
```

**В репозитории:**
```python
class UserRepository:
    @staticmethod
    def get_by_id(session: Session, user_id: str):
        return session.query(User).filter(User.id == user_id).first()
```

## 🔧 Полезные команды

```bash
# Запуск приложения
uvicorn main:app --reload

# Проверка подключения к БД
psql -d example_db

# Просмотр таблиц в БД
psql -d example_db -c "\dt"

# Остановка PostgreSQL (macOS)
brew services stop postgresql@14
```

## 📖 Дополнительные ресурсы

- [Официальная документация FastAPI](https://fastapi.tiangolo.com/)
- [SQLAlchemy документация](https://docs.sqlalchemy.org/)
- [PostgreSQL документация](https://www.postgresql.org/docs/)

## ❓ Частые вопросы

**Q: Как изменить порт?**
A: `uvicorn main:app --reload --port 8001`

**Q: База данных не подключается?**
A: Проверьте, что PostgreSQL запущен: `brew services list`

**Q: Я добавил новое поле в модель, но таблица не обновилась?**
A: Используйте `recreate_tables()`:
```python
from create_db import recreate_tables
recreate_tables()  # Пересоздаст таблицы с новой структурой
```
⚠️ Внимание: все данные удалятся!

**Q: Как посмотреть логи SQL запросов?**
A: В `database.py` установите `echo=True` (уже установлено)

**Q: Как добавить новую модель (таблицу)?**
A: 
1. Создайте файл в `models/`, наследуйтесь от `Base`
2. Перезапустите приложение - таблица создастся автоматически!

**Q: Зачем нужна функция recreate_tables()?**
A: SQLAlchemy не обновляет существующие таблицы автоматически. 
Если вы изменили модель (добавили поле), нужно пересоздать таблицы.
В разработке используйте `recreate_tables()`, в продакшене - миграции (Alembic).

---

Удачи в изучении FastAPI! 🚀

## 📖 docker commands

код чтоб стирать все
[//]: # (docker compose down -v)

[//]: # (docker compose up --build)
 
В Docker: 
docker compose up --build

Локально:
uvicorn main:app --reload 
