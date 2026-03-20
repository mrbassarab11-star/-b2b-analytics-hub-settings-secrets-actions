# B2B Analytics Hub - Docker Hub & GitHub Setup Guide

## 1. Docker Hub Регистрация и Подготовка

### 1.1 Создать Docker Hub аккаунт

1. Перейти на https://hub.docker.com
2. Нажать **Sign up**
3. Заполнить форму:
   - Username (будет использоваться в image URL)
   - Email
   - Password (сложный пароль)
4. Подтвердить email

### 1.2 Создать Docker Hub репозиторий

1. Зайти на https://hub.docker.com (с вашего аккаунта)
2. Нажать **Create Repository**
3. Заполнить:
   - **Repository name**: `b2b-analytics-hub`
   - **Visibility**: `Public` (для GitHub Actions) или `Private`
   - **Description**: "B2B Analytics Platform for Dairy Sales"
4. Нажать **Create**

### 1.3 Создать Personal Access Token (PAT)

1. Перейти на https://hub.docker.com/settings/security
2. Нажать **New Access Token**
3. Заполнить:
   - **Access Token Description**: `github-actions-token`
4. Нажать **Generate**
5. **Скопировать токен** (больше не будет показан!)

---

## 2. GitHub Подготовка

### 2.1 Создать приватный репозиторий

1. Перейти на https://github.com/new
2. Заполнить:
   - **Repository name**: `b2b-analytics-hub` (или другое название)
   - **Description**: "B2B Analytics Platform for Dairy Sales"
   - **Visibility**: `Private` ✅
   - ✅ **Add a README file**
   - ✅ **Add .gitignore** → Python
3. Нажать **Create repository**

### 2.2 Добавить Secrets для GitHub Actions

Перейти на `https://github.com/YOUR_USERNAME/b2b-analytics-hub/settings/secrets/actions`

Нажать **New repository secret** и добавить:

#### Secret 1: DOCKER_USERNAME
- **Name**: `DOCKER_USERNAME`
- **Value**: Ваш Docker Hub username (не email)

#### Secret 2: DOCKER_PASSWORD
- **Name**: `DOCKER_PASSWORD`
- **Value**: Personal Access Token из Docker Hub (из п.1.3)

Результат должен быть:
```
DOCKER_USERNAME = your-dockerhub-username
DOCKER_PASSWORD = dckr_pat_xxxxxxxxxxxxxxxxxxxxx
```

---

## 3. Управление доступом к приватному репозиторию

### 3.1 Добавить сотрудников (Collaborators)

Перейти на `https://github.com/YOUR_USERNAME/b2b-analytics-hub/settings/access`

Нажать **Invite a collaborator**:
- Ввести GitHub username или email коллеги
- Выбрать уровень доступа:
  - `Pull` — только читать
  - `Triage` — читать + комментировать issues
  - `Push` — читать + коммитить + пушить
  - `Maintain` — полный доступ кроме удаления репо
  - `Admin` — полный доступ

### 3.2 Управление ветками (Branch Protection)

Перейти на `https://github.com/YOUR_USERNAME/b2b-analytics-hub/settings/branches`

Нажать **Add branch protection rule**:
- **Branch name pattern**: `main`
- ✅ **Require a pull request before merging**
- ✅ **Require status checks to pass** (GitHub Actions)
- ✅ **Require branches to be up to date**

---

## 4. Локальное развёртывание

### 4.1 Установить Git

**Windows:**
- Скачать с https://git-scm.com/download/win
- Установить (использовать стандартные настройки)
- Перезагрузить PowerShell/CMD

**Linux/Mac:**
```bash
# Ubuntu/Debian
sudo apt install git

# macOS
brew install git
```

### 4.2 Настроить Git

```bash
git config --global user.name "Your Name"
git config --global user.email "your-email@example.com"

# Проверить
git config --global --list
```

### 4.3 Инициализировать локальный репозиторий

```bash
cd D:\FinalProject\b2b_analytics_hub

# Инициализировать
git init

# Добавить все файлы
git add .

# Первый коммит
git commit -m "Initial commit: B2B Analytics Hub" -m "- Flask backend with PostgreSQL" -m "- Interactive dashboard with filters" -m "- AI interpretation via OpenRouter" -m "- Docker & Docker Compose support" -m "Assisted-By: Gordon"

# Переименовать ветку в main (если нужно)
git branch -M main
```

### 4.4 Добавить удалённый репозиторий

```bash
# Скопировать URL с GitHub (кнопка Code → HTTPS или SSH)
git remote add origin https://github.com/YOUR_USERNAME/b2b-analytics-hub.git

# Проверить
git remote -v

# Загрузить на GitHub (впервые)
git push -u origin main
```

---

## 5. Рабочий процесс (Workflow)

### 5.1 После любых изменений

```bash
# Проверить изменённые файлы
git status

# Добавить в staging
git add .

# Коммитить
git commit -m "feat: add metrics API" -m "" -m "Assisted-By: Gordon"

# Пушить на GitHub
git push origin main
```

### 5.2 GitHub Actions автоматически:

1. ✅ Собирает Docker образ
2. ✅ Пушит в Docker Hub
3. ✅ Логирует результат

Проверить на `https://github.com/YOUR_USERNAME/b2b-analytics-hub/actions`

---

## 6. Использование Docker образа

### 6.1 Запуск из Docker Hub

```bash
# Скачать и запустить
docker run -d \
  --name b2b-analytics \
  -p 5000:5000 \
  -e DB_HOST=host.docker.internal \
  -e DB_USER=valery \
  -e DB_PASS=secret \
  YOUR_USERNAME/b2b-analytics-hub:latest

# Остановить
docker stop b2b-analytics
docker rm b2b-analytics
```

### 6.2 На сервере

```bash
# Скачать образ
docker pull YOUR_USERNAME/b2b-analytics-hub:latest

# Запустить с Docker Compose
docker compose -f docker-compose.yml up -d
```

---

## 7. Проверка

### 7.1 Проверить Docker Hub

Перейти на https://hub.docker.com/r/YOUR_USERNAME/b2b-analytics-hub

Должны быть теги:
- `latest`
- `main-xxxxx` (commit hash)
- `v1.0.0` (если создадите tag)

### 7.2 Проверить GitHub Actions

Перейти на `https://github.com/YOUR_USERNAME/b2b-analytics-hub/actions`

Должен быть workflow `Build and Push Docker Image` с статусом ✅

### 7.3 Протестировать локально

```bash
# Построить образ локально
docker build -t b2b-analytics-hub:test .

# Запустить
docker run -p 5000:5000 b2b-analytics-hub:test

# Открыть http://localhost:5000
```

---

## 8. Возможные проблемы

### Проблема: "denied: requested access to the resource is denied"

**Решение:**
```bash
# Проверить логин в Docker
docker login

# Ввести Docker Hub username и Personal Access Token
```

### Проблема: "Authentication required" при git push

**Решение:**
```bash
# Windows: использовать PAT вместо пароля
# macOS/Linux: сохранить credentials
git config --global credential.helper store
git push  # введёт username и PAT первый раз
```

### Проблема: GitHub Actions fails с "DOCKER_PASSWORD not found"

**Решение:**
1. Проверить secrets на `https://github.com/YOUR_USERNAME/b2b-analytics-hub/settings/secrets/actions`
2. Убедиться что именно `DOCKER_USERNAME` и `DOCKER_PASSWORD`
3. Перезапустить workflow вручную

---

## 9. Финальный Чеклист

- [ ] Docker Hub аккаунт создан
- [ ] Docker Hub репозиторий создан (`b2b-analytics-hub`)
- [ ] Personal Access Token создан в Docker Hub
- [ ] GitHub приватный репозиторий создан
- [ ] GitHub Secrets добавлены (`DOCKER_USERNAME`, `DOCKER_PASSWORD`)
- [ ] Git установлен локально
- [ ] Git configured (`git config --global user.name/email`)
- [ ] Локальный репозиторий инициализирован
- [ ] Первый коммит сделан
- [ ] Remote добавлен (`git remote add origin ...`)
- [ ] Код загружен на GitHub (`git push origin main`)
- [ ] GitHub Actions workflow запущен успешно
- [ ] Образ загружен в Docker Hub
- [ ] Образ можно скачать: `docker pull YOUR_USERNAME/b2b-analytics-hub:latest`

---

## 10. Быстрые команды

```bash
# Git
git init
git add .
git commit -m "message"
git push origin main
git pull origin main

# Docker Build
docker build -t your-username/b2b-analytics-hub:latest .
docker push your-username/b2b-analytics-hub:latest

# Docker Run
docker run -d -p 5000:5000 your-username/b2b-analytics-hub:latest

# Docker Compose
docker compose up -d
docker compose down
docker compose logs -f
docker compose ps
```

---

**Документация:**
- Docker Hub: https://hub.docker.com
- GitHub: https://github.com
- GitHub Actions: https://docs.github.com/en/actions
- Docker Docs: https://docs.docker.com

Успехов! 🚀
