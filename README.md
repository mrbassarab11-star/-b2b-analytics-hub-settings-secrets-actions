# B2B Analytics Hub

Платформа аналитики B2B продаж молочных продуктов с интерактивным дашбордом, AI интерпретацией и поддержкой Docker.

## 🎯 Возможности

- 📊 **4 KPI на главной странице** — выручка, маржа, кол-во продаж, средний чек
- 📈 **6 интерактивных метрик** — по категориям, регионам, менеджерам, сетям, каналам, трендам
- 🤖 **AI интерпретация** — LLM анализ данных через OpenRouter API
- 🎨 **Современный дизайн** — темная тема, glassmorphism, адаптивный layout
- 📊 **Визуализация** — Pie/Bar/Line графики через Plotly.js
- 🔍 **Фильтрация** — по регион, менеджер, сеть, тип клиента
- 🗄️ **PostgreSQL** — 139K+ записей о продажах

## 📊 Финансовые показатели (2025)

```
Выручка:        3.39 млрд ₽
Маржа:          2.07 млрд ₽
Рентабельность: 61%
```

## 🚀 Быстрый старт

### Требования
- Docker 20.10+
- Docker Compose 2.0+
- Git

### Локальный запуск

```bash
# Клонировать репозиторий
git clone https://github.com/YOUR_USERNAME/b2b-analytics-hub.git
cd b2b-analytics-hub

# Создать .env файл
cp .env.example .env

# Запустить контейнеры
docker compose up -d

# Приложение доступно на http://localhost:5000
# CloudBeaver (БД UI) на http://localhost:8978
```

### Развёртывание

```bash
# Построить образ
docker build -t your-username/b2b-analytics-hub:latest .

# Загрузить в Docker Hub
docker push your-username/b2b-analytics-hub:latest

# На сервере
docker pull your-username/b2b-analytics-hub:latest
docker compose up -d
```

## 🔧 Конфигурация

Переменные окружения в `.env`:

```env
# Database
DB_HOST=localhost
DB_PORT=5432
DB_NAME=analytics_db
DB_USER=valery
DB_PASS=secret

# LLM API (OpenRouter)
LLM_API_KEY=sk-xxx
LLM_MODEL=openrouter/auto

# Flask
FLASK_ENV=development
FLASK_DEBUG=True
```

## 📁 Структура проекта

```
├── app.py                 # Flask приложение
├── config.py              # Конфигурация
├── requirements.txt       # Python зависимости
├── Dockerfile             # Docker образ
├── docker-compose.yml     # Docker Compose конфигурация
│
├── models/
│   ├── metrics.py        # SQL метрики
│   └── helpers.py        # Вспомогательные функции
│
├── ai/
│   └── interpreter.py    # LLM интерпретация
│
├── templates/
│   ├── base.html         # Базовый шаблон
│   ├── index.html        # Главная страница
│   └── dashboard.html    # Дашборд
│
└── static/
    ├── js/
    │   ├── dashboard.js
    │   └── plotly.min.js
    └── css/              # Стили в base.html
```

## 🔗 API Endpoints

```
GET  /                 # Главная страница (4 KPI)
GET  /dashboard        # Интерактивный дашборд
GET  /api/metric       # API метрик
```

### GET /api/metric

**Параметры:**
```
metric=0              # Индекс метрики (0-11)
start_date=2025-01-01 # Начало периода
end_date=2025-12-31   # Конец периода
region_id=123         # Опционально
manager_id=5          # Опционально
network_id=1          # Опционально
client_type=restaurant # Опционально
```

**Пример:**
```bash
curl "http://localhost:5000/api/metric?metric=0&start_date=2025-01-01&end_date=2025-12-31"
```

## 🗄️ База данных

**Таблицы:**
- `fact_sales_b2b` — 139,493 записей о продажах
- `b2b_clients` — 90 B2B клиентов
- `managers` — 14 менеджеров
- `networks` — 20 розничных сетей
- `skus` — 50 товаров
- `stores` — 60 магазинов
- `regions` — 60 регионов
- `director_groups` — 8 групп директоров

## 🐳 Docker

### Построение образа

```bash
docker build -t b2b-analytics-hub:latest .
```

### Запуск контейнера

```bash
docker run -d \
  --name b2b-analytics \
  -p 5000:5000 \
  -e DB_HOST=host.docker.internal \
  b2b-analytics-hub:latest
```

### Docker Compose

```bash
# Запуск
docker compose up -d

# Остановка
docker compose down

# Логи
docker compose logs -f web

# Удаление томов
docker compose down -v
```

## 🚀 GitHub Actions CI/CD

Автоматическая сборка и публикация образа в Docker Hub.

Файл: `.github/workflows/docker.yml`

```yaml
name: Build and Push Docker Image

on:
  push:
    branches: [main]
    tags: ['v*']

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: docker/setup-buildx-action@v2
      - uses: docker/login-action@v2
        with:
          username: ${{ secrets.DOCKER_USERNAME }}
          password: ${{ secrets.DOCKER_PASSWORD }}
      - uses: docker/build-push-action@v4
        with:
          context: .
          push: true
          tags: ${{ secrets.DOCKER_USERNAME }}/b2b-analytics-hub:${{ github.sha }}
```

## 📝 Развёртывание на сервер

### Kubernetes (опционально)

```bash
kubectl apply -f k8s-deployment.yaml
```

### Docker Swarm

```bash
docker stack deploy -c docker-compose.yml b2b-analytics
```

## 🤖 AI Интерпретация

Требуется API ключ OpenRouter:

1. Зарегистрироваться на https://openrouter.ai
2. Создать API ключ
3. Добавить в `.env`:
   ```
   LLM_API_KEY=sk-xxx
   LLM_MODEL=openrouter/auto
   ```

## ⚠️ Известные ограничения

- Данные сгенерированы LLM (тестовые)
- Пул соединений ограничен на 10 одновременных запросов
- Требуется интернет для LLM интерпретации

## 🎯 Возможные улучшения

- [ ] Экспорт (CSV, Excel, PDF)
- [ ] Redis кеширование
- [ ] Сравнение периодов (MoM, YoY)
- [ ] Email уведомления
- [ ] Интеграция с CRM
- [ ] Поддержка нескольких языков
- [ ] Dark/Light mode переключатель

## 📞 Поддержка

При проблемах:

1. Проверить логи: `docker compose logs -f web`
2. Проверить БД: `docker compose logs -f db`
3. Убедиться в .env файле и API ключах
4. Перестартовать контейнеры: `docker compose restart`

## 📜 Лицензия

MIT License - см. LICENSE файл

## 👤 Автор

Разработано в сотрудничестве с Gordon (Docker AI Assistant)

---

**Последнее обновление:** 2026-03-20  
**Версия:** 1.0.0  
**Статус:** Production Ready
