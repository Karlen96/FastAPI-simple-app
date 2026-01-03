# Структура проекта

## 📁 Описание папок и файлов

```
fastapi_backend_template/
│
├── 📂 config.py                    # ВСЕ КОНСТАНТЫ И НАСТРОЙКИ
│   └── Настройки БД, секретные ключи, пути к папкам
│
├── 📂 main.py                      # Точка входа приложения
│   └── Создание FastAPI app, подключение роутеров
│
├── 📂 database.py                   # Подключение к БД
│   └── engine, SessionLocal, Base, get_db()
│
├── 📂 create_db.py                  # Управление БД
│   └── create_database(), recreate_tables(), drop_tables()
│
├── 📂 update_tables.py              # Скрипт для обновления таблиц
│
├── 📂 facade.py                     # Фасад для application layer
│
│
├── 📂 models/                       # МОДЕЛИ БД (SQLAlchemy)
│   ├── user/
│   │   └── user.py                 # Модель User (таблица users)
│   └── task/
│       └── task.py                 # Модели Task и TaskTranslation
│
├── 📂 schemas/                      # СХЕМЫ ДАННЫХ (Pydantic)
│   ├── auth_schemas.py             # Схемы для аутентификации
│   └── task_schemas.py             # Схемы для задач (request/response)
│
├── 📂 controllers/                  # КОНТРОЛЛЕРЫ (API endpoints)
│   ├── auth_controller/
│   │   └── auth_controller.py      # Регистрация, вход
│   ├── admin_controller/
│   │   └── admin_controller.py     # CRUD задач, создание админа
│   └── user_controller/
│       └── user_controller.py      # Получение списка задач
│
├── 📂 repositories/                 # РЕПОЗИТОРИИ (работа с БД)
│   ├── user_repository/
│   │   └── user_repository.py      # CRUD для User
│   └── task_repository/
│       └── task_repository.py      # CRUD для Task
│
├── 📂 application/                  # БИЗНЕС-ЛОГИКА
│   └── register_user/
│       └── register_user_application_service.py
│
├── 📂 shared/                       # ОБЩИЕ УТИЛИТЫ
│   ├── auth.py                     # Аутентификация и авторизация
│   ├── token.py                    # JWT токены
│   ├── transaction_manager.py     # Управление транзакциями
│   └── file_utils.py               # Работа с файлами
│
├── 📂 middlewares/                  # MIDDLEWARE
│   ├── cors_middleware.py          # CORS настройки
│   └── static_middleware.py        # Статические файлы
│
├── 📂 enums/                        # ПЕРЕЧИСЛЕНИЯ
│   └── user_type.py                # UserRole (admin/user)
│
└── 📂 task_images/                  # ПАПКА ДЛЯ ИЗОБРАЖЕНИЙ
    └── (создается автоматически)
```

## 🎯 Принципы организации

### 1. **Разделение ответственности:**
- **models/** - модели БД (SQLAlchemy) - структура таблиц
- **schemas/** - схемы данных (Pydantic) - валидация запросов/ответов
- **controllers/** - обработка HTTP запросов
- **repositories/** - работа с БД
- **application/** - бизнес-логика
- **shared/** - общие утилиты

### 2. **Константы:**
- **ВСЕ константы** находятся в `config.py`
- Никаких "магических" строк в коде
- Легко изменить настройки в одном месте

### 3. **Схемы данных:**
- **Request схемы** - для валидации входящих данных
- **Response схемы** - для структурирования ответов
- Все схемы в папке `schemas/`

### 4. **Модели БД:**
- Только структура таблиц
- Без бизнес-логики
- Все модели в папке `models/`

## 📝 Примеры использования

### Создание задачи (Swagger):
1. Откройте `POST /admin/tasks`
2. В поле `translations` введите JSON:
   ```json
   [{"language": "hy", "question": "Հայերեն հարց"}, {"language": "ru", "question": "Русский вопрос"}]
   ```
3. В поле `image` выберите файл изображения
4. Нажмите "Execute"

### Структура запроса:
- **translations** (Form, обязательное) - JSON строка с переводами
- **image** (File, опциональное) - файл изображения

### Структура ответа:
```json
{
  "id": "task-id",
  "image_path": "1703123456789.jpg",
  "created_at": "2024-01-15T10:30:00",
  "translations": [
    {"language": "hy", "question": "Հայերեն հարց"},
    {"language": "ru", "question": "Русский вопрос"}
  ]
}
```

## ✅ Что было улучшено:

1. ✅ Все константы перенесены в `config.py`
2. ✅ Создана папка `schemas/` для Pydantic моделей
3. ✅ Разделены request и response схемы
4. ✅ Добавлены примеры в Swagger документацию
5. ✅ Создана утилита `file_utils.py` для работы с файлами
6. ✅ Улучшена структура кода - все логично разделено
7. ✅ Добавлены подробные комментарии и описания

