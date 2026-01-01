# Инструкция по использованию приложения

## 🚀 Быстрый старт

1. **Обновите таблицы в базе данных:**
   ```bash
   python update_tables.py
   ```

2. **Запустите приложение:**
   ```bash
   uvicorn main:app --reload
   ```

3. **Откройте Swagger документацию:**
   http://127.0.0.1:8000/docs

## 📋 Пошаговая инструкция

### Шаг 1: Создание администратора

1. Откройте Swagger: http://127.0.0.1:8000/docs
2. Найдите endpoint `POST /admin/create_admin`
3. Нажмите "Try it out"
4. Введите данные:
   ```json
   {
     "email": "admin@example.com",
     "password": "admin123"
   }
   ```
5. Нажмите "Execute"
6. Сохраните ответ - это ваш первый администратор!

### Шаг 2: Вход как администратор

1. Найдите endpoint `POST /auth/sign_in`
2. Введите email и password администратора
3. Скопируйте `access_token` из ответа
4. Нажмите кнопку "Authorize" вверху Swagger
5. Вставьте токен в формате: `Bearer YOUR_TOKEN_HERE`
6. Нажмите "Authorize"

### Шаг 3: Создание задачи

1. Найдите endpoint `POST /admin/tasks`
2. Нажмите "Try it out"
3. Введите данные задачи:
   ```json
   {
     "image_path": "path/to/image.jpg",
     "translations": [
       {
         "language": "hy",
         "question": "Հայերեն հարց"
       },
       {
         "language": "ru",
         "question": "Русский вопрос"
       },
       {
         "language": "en",
         "question": "English question"
       }
     ]
   }
   ```
   **Важно:** Перевод на `hy` обязателен!
4. Нажмите "Execute"

### Шаг 4: Просмотр всех задач (админ)

1. Найдите endpoint `GET /admin/tasks`
2. Нажмите "Execute"
3. Увидите список всех задач со всеми переводами

### Шаг 5: Создание обычного пользователя

1. Найдите endpoint `POST /auth/sign_up`
2. Введите email и password
3. Пользователь создан с ролью "user"

### Шаг 6: Вход как пользователь

1. Найдите endpoint `POST /auth/sign_in`
2. Введите email и password пользователя
3. Скопируйте `access_token`
4. Нажмите "Authorize" и вставьте токен

### Шаг 7: Получение списка задач (пользователь)

1. Найдите endpoint `GET /user/tasks`
2. Можно указать параметр `language` (hy, ru, en)
3. Нажмите "Execute"
4. Получите список задач с переводами на выбранный язык

## 🔑 Endpoints

### Аутентификация (без авторизации)
- `POST /auth/sign_up` - Регистрация пользователя
- `POST /auth/sign_in` - Вход (получить токен)

### Администратор (требует токен админа)
- `POST /admin/create_admin` - Создать администратора (без токена)
- `POST /admin/tasks` - Создать задачу
- `GET /admin/tasks` - Получить все задачи
- `GET /admin/tasks/{task_id}` - Получить задачу по ID
- `PUT /admin/tasks/{task_id}` - Обновить задачу
- `DELETE /admin/tasks/{task_id}` - Удалить задачу

### Пользователь (требует токен)
- `GET /user/tasks?language=hy` - Получить список задач с переводами

## 📝 Формат данных

### Создание задачи:
```json
{
  "image_path": "path/to/image.jpg",  // опционально
  "translations": [
    {
      "language": "hy",  // обязательный
      "question": "Հայերեն հարց"
    },
    {
      "language": "ru",  // опциональный
      "question": "Русский вопрос"
    },
    {
      "language": "en",  // опциональный
      "question": "English question"
    }
  ]
}
```

### Ответ при получении задач (пользователь):
```json
{
  "tasks": [
    {
      "id": "task-id",
      "image_path": "path/to/image.jpg",
      "question": "Հայերեն հարց",
      "language": "hy"
    }
  ],
  "total": 1
}
```

## ⚠️ Важные моменты

1. **Перевод на `hy` обязателен** при создании задачи
2. **Токен действителен 1 день**
3. **Только администраторы** могут создавать/обновлять/удалять задачи
4. **Все пользователи** могут просматривать задачи
5. При запросе задач пользователем, если перевода на выбранный язык нет, используется `hy`

## 🔒 Авторизация в Swagger

1. Получите токен через `/auth/sign_in`
2. Нажмите кнопку "Authorize" (зеленая, справа вверху)
3. Введите: `Bearer YOUR_TOKEN`
4. Нажмите "Authorize"
5. Теперь все запросы будут отправляться с токеном!

