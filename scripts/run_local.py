import os
import sys
# Добавляем корень проекта в PATH
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from dotenv import load_dotenv
from config import Config

# Загружаем переменные окружения
dotenv_path = os.path.join(os.path.dirname(__file__), '..', '.env')
if not os.path.exists(dotenv_path):
    print("❌ Файл .env не найден!")
    print("Создайте файл .env из примера:")
    print("cp .env.example .env")
    print("Затем добавьте ваш LLM_API_KEY")
    sys.exit(1)

load_dotenv(dotenv_path)

# Проверяем, нужно ли инициализировать базу данных
if len(sys.argv) > 1 and sys.argv[1] == '--init-db':
    try:
        from scripts.init_db import init_database
        print("🔄 Инициализация базы данных...")
        init_database()
        print("✅ База данных инициализирована")
    except ImportError as e:
        print(f"❌ Ошибка при инициализации базы данных: {e}")
        sys.exit(1)

# Импортируем приложение после загрузки env
from app import app

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
    print("✅ Приложение запущено: http://localhost:5000")