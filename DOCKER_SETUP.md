# Настройка Docker

## Быстрый старт

### 1. Запуск в Docker

```bash
# Собрать и запустить контейнеры
docker compose up --build

# Или в фоновом режиме
docker compose up -d --build
```

Приложение будет доступно по адресу: http://localhost:8000

### 2. Локальный запуск (без Docker)

```bash
# Активируйте виртуальное окружение
source .venv/bin/activate  # или .venv\Scripts\activate на Windows

# Убедитесь что PostgreSQL запущен локально
# На macOS: brew services start postgresql@14

# Запустите приложение
uvicorn main:app --reload
```

## Конфигурация

### Docker
В Docker конфигурация задается через переменные окружения в `docker-compose.yml`:
- `DATABASE_HOST=db` (имя сервиса из docker-compose)
- `DATABASE_PORT=5432`
- `DATABASE_NAME=example_db`
- `DB_USER=postgres`
- `DATABASE_PASSWORD=postgres`

### Локально
Локально используются значения по умолчанию из `config.py`:
- `DATABASE_HOST=localhost`
- `DATABASE_PORT=5432`
- `DATABASE_NAME=example_db`
- `DB_USER=<ваш_username>` (автоматически определяется)

Можно переопределить через переменные окружения или создать `.env` файл.

## Порты

- **Приложение**: `8000` (локально и в Docker)
- **PostgreSQL (Docker)**: `5434` (локально) → `5432` (в контейнере)
- **PostgreSQL (локально)**: `5432`

## Полезные команды

```bash
# Остановить контейнеры
docker compose down

# Остановить и удалить volumes (удалит данные БД)
docker compose down -v

# Просмотр логов
docker compose logs -f

# Войти в контейнер приложения
docker compose exec app bash

# Войти в контейнер БД
docker compose exec db psql -U postgres -d example_db

# Пересоздать таблицы (внутри контейнера)
docker compose exec app python -c "from create_db import recreate_tables; recreate_tables()"
```

## Решение проблем

### Ошибка подключения к БД
1. Убедитесь что контейнер БД запущен: `docker compose ps`
2. Проверьте логи: `docker compose logs db`
3. Убедитесь что в `docker-compose.yml` правильно указан `DATABASE_HOST=db`

### Таблицы не создаются
1. Проверьте подключение: `docker compose exec app python -c "from database import engine; engine.connect()"`
2. Создайте таблицы вручную: `docker compose exec app python -c "from create_db import recreate_tables; recreate_tables()"`

