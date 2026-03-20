import os
import sys

# Добавляем корень проекта в PATH
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

import psycopg2
from config import Config

def init_database():
    try:
        connection = psycopg2.connect(
            host=Config.DB_HOST,
            port=Config.DB_PORT,
            database=Config.DB_NAME,
            user=Config.DB_USER,
            password=Config.DB_PASS
        )
        cursor = connection.cursor()

        # Удаляем таблицы в правильном порядке (сначала дочерние)
        tables_to_drop = [
            'fact_sales_b2b',
            'director_groups',
            'b2b_clients',
            'managers',
            'networks',
            'skus',
            'stores'
        ]

        for table in tables_to_drop:
            cursor.execute(f'DROP TABLE IF EXISTS "{table}" CASCADE')

        # Создаем таблицы в правильном порядке
        # 1. stores
        cursor.execute("""
            CREATE TABLE stores (
                store_id INTEGER PRIMARY KEY,
                store_name TEXT NOT NULL,
                address TEXT,
                region_id INTEGER
            )
        """)

        # 2. networks
        cursor.execute("""
            CREATE TABLE networks (
                network_id INTEGER PRIMARY KEY,
                network_name TEXT NOT NULL
            )
        """)

        # 3. managers
        cursor.execute("""
            CREATE TABLE managers (
                manager_id INTEGER PRIMARY KEY,
                full_name TEXT NOT NULL,
                email TEXT,
                department TEXT
            )
        """)

        # 4. skus
        cursor.execute("""
            CREATE TABLE skus (
                sku_id INTEGER PRIMARY KEY,
                sku_code TEXT NOT NULL,
                sku_name TEXT NOT NULL,
                category TEXT,
                unit TEXT,
                is_active BOOLEAN NOT NULL
            )
        """)

        # 5. b2b_clients
        cursor.execute("""
            CREATE TABLE b2b_clients (
                client_id INTEGER PRIMARY KEY,
                client_name TEXT NOT NULL,
                client_type TEXT NOT NULL,
                region_id INTEGER,
                contact_person TEXT,
                email TEXT
            )
        """)

        # 6. director_groups
        cursor.execute("""
            CREATE TABLE director_groups (
                group_id INTEGER PRIMARY KEY,
                group_name TEXT NOT NULL,
                manager_id INTEGER REFERENCES managers(manager_id)
            )
        """)

        # 7. fact_sales_b2b
        cursor.execute("""
            CREATE TABLE fact_sales_b2b (
                client_id INTEGER REFERENCES b2b_clients(client_id),
                sku_id INTEGER REFERENCES skus(sku_id),
                sale_date DATE,
                qty NUMERIC,
                price_unit NUMERIC,
                revenue NUMERIC,
                cost_price NUMERIC,
                manager_id INTEGER REFERENCES managers(manager_id),
                network_id INTEGER REFERENCES networks(network_id),
                PRIMARY KEY (client_id, sku_id, sale_date)
            )
        """)

        connection.commit()
        print("✅ Схема восстановлена")

    except Exception as e:
        print(f"❌ Ошибка инициализации БД: {e}")
        connection.rollback()
    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'connection' in locals():
            connection.close()

if __name__ == "__main__":
    init_database()
