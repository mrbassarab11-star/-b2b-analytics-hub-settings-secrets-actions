# Dockerfile для B2B Analytics Hub

## Стадии построения

### 1. Builder Stage
- Образ: `python:3.12-slim`
- Установка зависимостей из `requirements.txt`
- Кешируется: Yes

### 2. Runner Stage
- Образ: `python:3.12-slim` (лёгкий образ ~150MB)
- Копирование виртуального окружения из Builder
- Копирование приложения
- Экспозиция порта 5000
- Health check каждые 30 сек
- ENTRYPOINT: `gunicorn`

## Размер образа
~450MB (с зависимостями)

## Переменные окружения (требуемые)
```
DB_HOST=localhost
DB_PORT=5432
DB_NAME=analytics_db
DB_USER=valery
DB_PASS=secret
LLM_API_KEY=sk-xxx
LLM_MODEL=openrouter/auto
```

## Команды сборки

```bash
# Построить локально
docker build -t b2b-analytics-hub:latest .

# Построить с тегом Docker Hub
docker build -t your-username/b2b-analytics-hub:latest .

# Построить с multiple tags
docker build -t your-username/b2b-analytics-hub:latest \
             -t your-username/b2b-analytics-hub:v1.0.0 \
             -t your-username/b2b-analytics-hub:main .

# Запустить
docker run -d \
  --name b2b-analytics \
  -p 5000:5000 \
  -e DB_HOST=host.docker.internal \
  b2b-analytics-hub:latest

# Запустить с Docker Compose
docker compose up -d
```

## Оптимизации

1. **Multi-stage build** — уменьшает размер образа
2. **python:3.12-slim** — базовый образ без лишних пакетов
3. **--no-cache-dir** — удаляет pip кеш
4. **Health check** — автоматическое перезагрузка при сбое
5. **User permissions** — (опционально) создать непривилегированного пользователя

## Возможные улучшения

- Создать непривилегированного пользователя
- Использовать `python:3.12-alpine` (~90MB базовый образ)
- Добавить SECURITY_HEADERS в nginx
- Кеширование зависимостей в layer

## Troubleshooting

**Ошибка: "psycopg2 installation failed"**
```bash
# Решение: использовать psycopg2-binary вместо psycopg2
pip install psycopg2-binary
```

**Ошибка: "Flask app not found"**
```bash
# Проверить что app.py в корне проекта
# Проверить что COPY app.py . выполнена в Dockerfile
```

**Ошибка: "Health check failed"**
```bash
# Проверить что приложение слушает на 0.0.0.0:5000
# Добавить логирование в Flask app
```

## Документация

- https://docs.docker.com/engine/reference/builder/
- https://docs.docker.com/build/cache/
- https://docs.docker.com/engine/reference/commandline/build/
