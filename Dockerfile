FROM python:3.12-slim AS builder

WORKDIR /app

# Копируем файлы зависимостей
COPY requirements.txt .

# Устанавливаем зависимости
RUN pip install --no-cache-dir -r requirements.txt

# Создаем runner stage
FROM python:3.12-slim AS runner

WORKDIR /app

# Копируем зависимости из builder stage
COPY --from=builder /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages

# Копируем приложение
COPY app.py .
COPY config.py .
COPY models/ models/
COPY ai/ ai/
COPY templates/ templates/
COPY static/ static/
COPY requirements.txt .
COPY .env .

# Устанавливаем gunicorn
RUN pip install --no-cache-dir gunicorn

EXPOSE 5000

# HEALTHCHECK
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:5000/ || exit 1

# Запуск приложения
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]