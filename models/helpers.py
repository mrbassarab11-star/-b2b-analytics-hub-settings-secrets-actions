import logging
from config import Config
from psycopg2 import connect

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def get_regions():
    """Получает уникальные region_id из таблицы regions"""
    try:
        with connect(
            host=Config.DB_HOST,
            port=Config.DB_PORT,
            database=Config.DB_NAME,
            user=Config.DB_USER,
            password=Config.DB_PASS
        ) as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT region_id, region_name
                    FROM regions
                    ORDER BY region_name
                """)
                result = []
                for r in cur.fetchall():
                    region_id = str(r[0])
                    region_name = r[1]
                    if region_name is None:
                        region_name = f"Регион {region_id}"
                    result.append({"id": region_id, "name": region_name})
                if not result:
                    logger.warning("get_regions: Empty result from database")
                return result
    except Exception as e:
        logger.error(f"DB error: {str(e)}")
        return []

def get_managers():
    """Получает список менеджеров"""
    try:
        with connect(
            host=Config.DB_HOST,
            port=Config.DB_PORT,
            database=Config.DB_NAME,
            user=Config.DB_USER,
            password=Config.DB_PASS
        ) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT manager_id, full_name FROM managers ORDER BY full_name")
                result = [{"id": str(r[0]), "name": r[1]} for r in cur.fetchall()]
                if not result:
                    logger.warning("get_managers: Empty result from database")
                return result
    except Exception as e:
        logger.error(f"DB error: {str(e)}")
        return []

def get_networks():
    """Получает сети"""
    try:
        with connect(
            host=Config.DB_HOST,
            port=Config.DB_PORT,
            database=Config.DB_NAME,
            user=Config.DB_USER,
            password=Config.DB_PASS
        ) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT network_id, network_name FROM networks ORDER BY network_name")
                rows = cur.fetchall()
                if not rows:
                    logger.warning("get_networks: Empty result from database")
                    return []
                return [{"id": str(r[0]), "name": r[1]} for r in rows]
    except Exception as e:
        logger.error(f"DB error: {str(e)}")
        return []

def get_client_types():
    """Получает типы клиентов"""
    try:
        with connect(
            host=Config.DB_HOST,
            port=Config.DB_PORT,
            database=Config.DB_NAME,
            user=Config.DB_USER,
            password=Config.DB_PASS
        ) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT DISTINCT client_type FROM b2b_clients ORDER BY client_type")
                result = [r[0] for r in cur.fetchall()]
                if not result:
                    logger.warning("get_client_types: Empty result from database")
                return result
    except Exception as e:
        logger.error(f"DB error: {str(e)}")
        return []