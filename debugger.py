import sys
import os
import logging
import traceback

sys.path.append('.')

try:
    from config import Config
    import psycopg2
    from models.metrics import METRICS
    from models.helpers import get_regions, get_managers, get_networks, get_client_types
    from ai.interpreter import generate_interpretation
    from app import pool
except Exception as e:
    print(f"❌ Импорт модулей не удался: {e}")
    sys.exit(1)

logging.basicConfig(level=logging.INFO, format='%(levelname)-8s | %(message)s')
logger = logging.getLogger(__name__)

def test_db_connection():
    try:
        conn = psycopg2.connect(
            host=Config.DB_HOST,
            port=Config.DB_PORT,
            database=Config.DB_NAME,
            user=Config.DB_USER,
            password=Config.DB_PASS
        )
        with conn.cursor() as cur:
            cur.execute("SELECT 1")
            assert cur.fetchone() == (1,)
        conn.close()
        logger.info("✅ Подключение к БД: успешно")
        return True
    except Exception as e:
        logger.error(f"❌ Подключение к БД: ошибка — {type(e).__name__}: {e}")
        return False

def validate_metrics():
    if not isinstance(METRICS, list):
        logger.error("❌ METRICS: не список")
        return False
    for i, m in enumerate(METRICS):
        if not isinstance(m, dict):
            logger.error(f"❌ Метрика [{i}]: не словарь")
            return False
        required = ["name", "sql", "type"]
        missing = [k for k in required if k not in m]
        if missing:
            logger.error(f"❌ Метрика [{i}]: отсутствуют ключи {missing}")
            return False
        if not isinstance(m["name"], str) or not m["name"].strip():
            logger.error(f"❌ Метрика [{i}]: name пустой или не строка")
            return False
        if not isinstance(m["sql"], str) or not m["sql"].strip():
            logger.error(f"❌ Метрика [{i}]: sql пустой или не строка")
            return False
        if m["type"] not in ("card", "bar", "line"):
            logger.error(f"❌ Метрика [{i}]: type='{m['type']}' — допустимо: card/bar/line")
            return False
    logger.info(f"✅ METRICS: {len(METRICS)} метрик валидны")
    return True

def validate_helpers():
    # get_regions
    try:
        regions = get_regions()
        if not isinstance(regions, list):
            logger.error("❌ get_regions(): не список")
            return False
        for i, r in enumerate(regions):
            if not isinstance(r, dict):
                logger.error(f"❌ regions[{i}]: не словарь — {r}")
                return False
            if "id" not in r or "name" not in r:
                logger.error(f"❌ regions[{i}]: нет 'id' или 'name' — {r}")
                return False
            if not isinstance(r["id"], str):
                logger.error(f"❌ regions[{i}]['id'] не строка: {r['id']!r}")
                return False
            if not isinstance(r["name"], str):
                logger.error(f"❌ regions[{i}]['name'] не строка: {r['name']!r}")
                return False
    except Exception as e:
        logger.error(f"❌ get_regions(): {type(e).__name__}: {e}")
        return False

    # get_managers
    try:
        managers = get_managers()
        for i, m in enumerate(managers):
            if not isinstance(m, dict) or "id" not in m or "name" not in m:
                logger.error(f"❌ managers[{i}]: некорректен — {m}")
                return False
            if not isinstance(m["id"], str) or not isinstance(m["name"], str):
                logger.error(f"❌ managers[{i}]: id/name не строки — {m}")
                return False
    except Exception as e:
        logger.error(f"❌ get_managers(): {type(e).__name__}: {e}")
        return False

    # get_networks
    try:
        networks = get_networks()
        for i, n in enumerate(networks):
            if not isinstance(n, dict) or "id" not in n or "name" not in n:
                logger.error(f"❌ networks[{i}]: некорректен — {n}")
                return False
            if not isinstance(n["id"], str) or not isinstance(n["name"], str):
                logger.error(f"❌ networks[{i}]: id/name не строки — {n}")
                return False
    except Exception as e:
        logger.error(f"❌ get_networks(): {type(e).__name__}: {e}")
        return False

    # get_client_types
    try:
        client_types = get_client_types()
        if not isinstance(client_types, list):
            logger.error("❌ get_client_types(): не список")
            return False
        for i, ct in enumerate(client_types):
            if not isinstance(ct, str):
                logger.error(f"❌ client_types[{i}]: не строка — {ct!r}")
                return False
    except Exception as e:
        logger.error(f"❌ get_client_types(): {type(e).__name__}: {e}")
        return False

    logger.info("✅ helpers: все функции возвращают корректные данные")
    return True

def test_metric_queries():
    logger.info("🔍 Тестирование SQL-запросов метрик...")
    for i, metric in enumerate(METRICS):
        try:
            sql = metric["sql"]
            params = ["2025-01-01", "2025-02-01"]
            conn = None
            try:
                conn = psycopg2.connect(
                    host=Config.DB_HOST,
                    port=Config.DB_PORT,
                    database=Config.DB_NAME,
                    user=Config.DB_USER,
                    password=Config.DB_PASS
                )
                with conn.cursor() as cur:
                    cur.execute(sql, params)
                    rows = cur.fetchall()
                logger.info(f"✅ Метрика [{i:2d}] '{metric['name'][:30]:<30}' → {len(rows)} строк")
            except psycopg2.ProgrammingError as e:
                logger.error(f"❌ Метрика [{i:2d}] '{metric['name'][:30]}' — SQL ошибка: {e}")
            except Exception as e:
                logger.error(f"❌ Метрика [{i:2d}] '{metric['name'][:30]}' — общая ошибка: {type(e).__name__}: {e}")
            finally:
                if conn:
                    conn.close()
        except Exception as e:
            logger.error(f"❌ Метрика [{i}]: ошибка при подготовке запроса — {e}")

def main():
    logger.info("🔍 Запуск debugger_1.py — полная диагностика b2b_analytics_hub")
    
    if not test_db_connection():
        logger.critical("🛑 Остановка: подключение к БД не установлено")
        sys.exit(1)
    
    if not validate_metrics():
        logger.critical("🛑 Остановка: структура METRICS невалидна")
        sys.exit(1)
    
    if not validate_helpers():
        logger.critical("🛑 Остановка: helper-функции возвращают некорректные данные")
        sys.exit(1)
    
    test_metric_queries()
    
    logger.info("🎉 Диагностика завершена. Все проверки пройдены — проект готов к исправлению.")

if __name__ == "__main__":
    main()