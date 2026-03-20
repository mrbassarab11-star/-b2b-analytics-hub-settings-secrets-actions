#!/bin/bash
# Скрипт для коммита PROJECT_STATE.md в Git

cd D:\FinalProject\b2b_analytics_hub

# Добавить файл
git add PROJECT_STATE.md

# Закоммитить с описанием
git commit -m "docs: добавлен PROJECT_STATE.md с полным описанием проекта

- Базовая информация о проекте (Flask + PostgreSQL)
- Конфигурация БД (analytics_db с 139,493 продажами)
- Архитектура Backend (Flask API с фильтрацией)
- AI интерпретация данных с преобразованием ID в названия
- Дизайн (темная тема, голубые акценты, Glassmorphism)
- Типы графиков (Pie/Bar/Line в зависимости от кол-ва)
- Инструкции запуска и Docker команды
- Контрольный список функциональности

Assisted-By: Gordon"

# Просмотреть статус
git status
