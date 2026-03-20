# Quick Reference - GitHub + Docker Setup

## 1️⃣ Docker Hub Регистрация (5 минут)

```
1. Перейти https://hub.docker.com
2. Sign up → заполнить форму
3. Settings → Security → New Access Token
4. Скопировать токен (больше не покажется!)
```

**Результат:**
- Docker Hub username: `your-username`
- Docker Hub Personal Access Token: `dckr_pat_xxxxx`

---

## 2️⃣ GitHub Репозиторий (5 минут)

```
1. Перейти https://github.com/new
2. Repository name: b2b-analytics-hub
3. Visibility: Private ✅
4. Create repository
```

**Результат:**
- Репозиторий URL: `https://github.com/YOUR_USERNAME/b2b-analytics-hub.git`

---

## 3️⃣ GitHub Secrets (2 минуты)

Перейти: `https://github.com/YOUR_USERNAME/b2b-analytics-hub/settings/secrets/actions`

Добавить 2 secrets:

```
Name: DOCKER_USERNAME
Value: your-dockerhub-username

Name: DOCKER_PASSWORD
Value: dckr_pat_xxxxx (Personal Access Token)
```

---

## 4️⃣ Инициализировать Git Локально

### Windows:
```batch
cd D:\FinalProject\b2b_analytics_hub
git-setup.bat
```

### macOS/Linux:
```bash
cd D:\FinalProject\b2b_analytics_hub
chmod +x git-setup.sh
./git-setup.sh
```

**Что происходит:**
- ✅ Git инициализирован
- ✅ Все файлы добавлены
- ✅ Первый коммит создан

---

## 5️⃣ Загрузить на GitHub

```bash
git remote add origin https://github.com/YOUR_USERNAME/b2b-analytics-hub.git
git push -u origin main
```

**Результат:**
- ✅ Код на GitHub
- ✅ GitHub Actions workflow запускается автоматически
- ✅ Docker образ собирается и пушится в Docker Hub

---

## 6️⃣ Проверка

### Проверить GitHub Actions:
```
https://github.com/YOUR_USERNAME/b2b-analytics-hub/actions
```
Ищем workflow `Build and Push Docker Image` с ✅ статусом

### Проверить Docker Hub:
```
https://hub.docker.com/r/your-username/b2b-analytics-hub
```
Ищем теги: `latest`, `main-xxxxx`, etc.

### Запустить образ:
```bash
docker pull your-username/b2b-analytics-hub:latest
docker run -d -p 5000:5000 your-username/b2b-analytics-hub:latest
# Открыть http://localhost:5000
```

---

## 📋 Чеклист

- [ ] Docker Hub аккаунт создан
- [ ] Docker Hub Personal Access Token создан
- [ ] GitHub приватный репозиторий создан
- [ ] GitHub Secrets добавлены
- [ ] Git инициализирован локально
- [ ] git-setup.bat/sh выполнен
- [ ] git remote add origin выполнен
- [ ] git push -u origin main выполнен
- [ ] GitHub Actions workflow запущен ✅
- [ ] Образ в Docker Hub есть
- [ ] Образ запускается локально

---

## 🚀 Рабочий процесс

### После каждых изменений:
```bash
git add .
git commit -m "feat: description" -m "" -m "Assisted-By: Gordon"
git push origin main
```

### GitHub Actions автоматически:
1. Собирает Docker образ
2. Пушит в Docker Hub
3. Логирует результат в https://github.com/YOUR_USERNAME/b2b-analytics-hub/actions

---

## ⚠️ Типичные ошибки

| Ошибка | Решение |
|--------|---------|
| "denied: requested access to the resource is denied" | `docker login` и ввести Docker Hub username + PAT |
| "DOCKER_PASSWORD not found" в GitHub Actions | Проверить secrets на GitHub → Settings → Secrets |
| "git push: authentication failed" | Использовать Personal Access Token вместо пароля |
| "fatal: not a git repository" | Запустить `git init` в корне проекта |

---

## 📚 Полная документация

- **GITHUB_DOCKER_SETUP.md** — Подробный гайд (все шаги)
- **README.md** — Как использовать проект
- **DOCKERFILE_INFO.md** — О Dockerfile
- **git-setup.bat** / **git-setup.sh** — Автоматическая инициализация

---

## 🔗 Полезные ссылки

- Docker Hub: https://hub.docker.com
- GitHub: https://github.com
- GitHub Docs: https://docs.github.com/en/get-started
- GitHub Actions: https://docs.github.com/en/actions

---

**Вопросы?** → Смотри GITHUB_DOCKER_SETUP.md для подробных инструкций

**Готово!** Ваш проект теперь интегрирован с GitHub и Docker Hub! 🚀
