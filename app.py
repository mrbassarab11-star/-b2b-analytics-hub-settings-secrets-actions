import os
import logging
from flask import Flask, render_template, request, jsonify
from psycopg2 import connect
from psycopg2.pool import SimpleConnectionPool
from datetime import datetime
from config import Config
from models.metrics import METRICS
from ai.interpreter import generate_interpretation

app = Flask(__name__)
app.config.from_object(Config)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Создаём пул соединений
try:
    pool = SimpleConnectionPool(
        1, 10,
        host=Config.DB_HOST,
        port=Config.DB_PORT,
        database=Config.DB_NAME,
        user=Config.DB_USER,
        password=Config.DB_PASS
    )
    logger.info("✅ Пул соединений создан")
except Exception as e:
    logger.error(f"❌ Ошибка создания пула: {e}")
    raise

def get_index_cards():
    """Получает данные для четырёх карточек на главной странице"""
    cards = []
    conn = None
    
    try:
        conn = pool.getconn()
        cursor = conn.cursor()
        
        # Текущий период: весь год 2025
        start_date = '2025-01-01'
        end_date = '2025-12-31'
        period = f"{start_date} — {end_date}"
        
        # 1. Общая выручка
        cursor.execute(
            "SELECT SUM(revenue) FROM fact_sales_b2b WHERE sale_date >= %s AND sale_date < %s",
            (start_date, end_date)
        )
        revenue = cursor.fetchone()[0] or 0
        cards.append({
            "name": "Общая выручка",
            "value": f"{revenue:,.0f} ₽" if revenue else "0 ₽",
            "period": period,
            "interpretation": generate_interpretation("Общая выручка", revenue, 0, period, {})
        })
        
        # 2. Общая маржа (маржа = выручка - себестоимость)
        cursor.execute(
            "SELECT SUM(revenue - cost_price * qty) FROM fact_sales_b2b WHERE sale_date >= %s AND sale_date < %s",
            (start_date, end_date)
        )
        margin = cursor.fetchone()[0] or 0
        cards.append({
            "name": "Общая маржа",
            "value": f"{margin:,.0f} ₽" if margin else "0 ₽",
            "period": period,
            "interpretation": generate_interpretation("Общая маржа", margin, 0, period, {})
        })
        
        # 3. Количество активных SKU
        cursor.execute(
            "SELECT COUNT(DISTINCT sku_id) FROM fact_sales_b2b WHERE sale_date >= %s AND sale_date < %s",
            (start_date, end_date)
        )
        active_skus = cursor.fetchone()[0] or 0
        cards.append({
            "name": "Количество активных SKU",
            "value": f"{active_skus:,} шт",
            "period": period,
            "interpretation": generate_interpretation("Количество активных SKU", active_skus, 0, period, {})
        })
        
        # 4. Средний чек
        cursor.execute(
            "SELECT SUM(revenue) / NULLIF(COUNT(*), 0) FROM fact_sales_b2b WHERE sale_date >= %s AND sale_date < %s",
            (start_date, end_date)
        )
        avg_check = cursor.fetchone()[0] or 0
        cards.append({
            "name": "Средний чек",
            "value": f"{avg_check:,.0f} ₽" if avg_check else "0 ₽",
            "period": period,
            "interpretation": generate_interpretation("Средний чек", avg_check, 0, period, {})
        })
        
        cursor.close()
        conn.commit()
        
    except Exception as e:
        logger.error(f"Error getting index cards: {e}")
        cards = [
            {"name": "Общая выручка", "value": "—", "period": "", "interpretation": "Ошибка загрузки данных"},
            {"name": "Общая маржа", "value": "—", "period": "", "interpretation": "Ошибка загрузки данных"},
            {"name": "Количество активных SKU", "value": "—", "period": "", "interpretation": "Ошибка загрузки данных"},
            {"name": "Средний чек", "value": "—", "period": "", "interpretation": "Ошибка загрузки данных"},
        ]
    finally:
        if conn:
            try:
                pool.putconn(conn)
            except:
                pass
    
    return cards

def get_filter_display_names(filters):
    """Получает названия для фильтров из БД"""
    display_names = {}
    conn = None
    
    try:
        conn = pool.getconn()
        
        # Менеджер
        if filters.get('manager_id'):
            try:
                manager_id = int(filters['manager_id'])
                cursor = conn.cursor()
                cursor.execute("SELECT full_name FROM managers WHERE manager_id = %s", (manager_id,))
                result = cursor.fetchone()
                if result:
                    display_names['manager_name'] = result[0]
                cursor.close()
            except (ValueError, TypeError):
                pass
        
        # Сеть
        if filters.get('network_id'):
            try:
                network_id = int(filters['network_id'])
                cursor = conn.cursor()
                cursor.execute("SELECT network_name FROM networks WHERE network_id = %s", (network_id,))
                result = cursor.fetchone()
                if result:
                    display_names['network_name'] = result[0]
                cursor.close()
            except (ValueError, TypeError):
                pass
        
        # Регион
        if filters.get('region_id'):
            try:
                region_id = int(filters['region_id'])
                cursor = conn.cursor()
                cursor.execute("SELECT region_name FROM regions WHERE region_id = %s", (region_id,))
                result = cursor.fetchone()
                if result:
                    display_names['region_name'] = result[0]
                cursor.close()
            except (ValueError, TypeError):
                pass
        
        conn.commit()
    except Exception as e:
        logger.error(f"Error getting filter names: {e}")
    finally:
        if conn:
            try:
                pool.putconn(conn)
            except:
                pass
    
    return display_names

@app.route('/')
def index():
    cards = get_index_cards()
    return render_template('index.html', cards=cards)

@app.route('/dashboard')
def dashboard():
    from models.helpers import get_regions, get_managers, get_networks, get_client_types
    return render_template(
        'dashboard.html',
        metrics=METRICS,
        regions=get_regions(),
        managers=get_managers(),
        networks=get_networks(),
        client_types=get_client_types()
    )

@app.route('/api/metric')
def get_metric():
    conn = None
    try:
        metric_index = int(request.args.get('metric', 0))
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        region_id = request.args.get('region_id')
        
        if region_id is not None and region_id != '':
            try:
                region_id = int(region_id)
            except ValueError:
                return jsonify({"error": "region_id must be integer"}), 400
        else:
            region_id = None
        
        manager_id = request.args.get('manager_id')
        if manager_id == '':
            manager_id = None
            
        network_id = request.args.get('network_id')
        if network_id == '':
            network_id = None
            
        client_type = request.args.get('client_type')
        if client_type == '':
            client_type = None

        if metric_index < 0 or metric_index >= len(METRICS):
            return jsonify({"error": "Invalid metric index"}), 400

        metric = METRICS[metric_index]
        sql_query = metric["sql"]

        params = []
        where_clauses = []

        # Даты - ВСЕГДА добавляются первыми
        params.extend([start_date, end_date])

        # Проверяем какие таблицы есть в запросе
        sql_upper = sql_query.upper()
        has_clients_join = 'JOIN b2b_clients' in sql_upper or 'b2b_clients c' in sql_upper
        has_regions_join = 'JOIN regions' in sql_upper or 'JOIN stores' in sql_upper
        
        # Фильтры - добавляются только если установлены И таблица присутствует в запросе
        if region_id is not None and has_regions_join:
            where_clauses.append("r.region_id = %s")
            params.append(region_id)
            
        if manager_id is not None:
            where_clauses.append("f.manager_id = %s")
            params.append(manager_id)
            
        if network_id is not None:
            where_clauses.append("f.network_id = %s")
            params.append(network_id)
            
        if client_type is not None and has_clients_join:
            where_clauses.append("c.client_type = %s")
            params.append(client_type)

        # Встраиваем WHERE ДО ORDER BY / GROUP BY
        if where_clauses:
            # Находим позицию ORDER BY / GROUP BY
            insert_pos = len(sql_query)
            
            # Ищем последний GROUP BY или первый ORDER BY
            group_pos = sql_upper.rfind('GROUP BY')
            order_pos = sql_upper.rfind('ORDER BY')
            
            if group_pos != -1 and order_pos != -1:
                insert_pos = min(group_pos, order_pos)
            elif group_pos != -1:
                insert_pos = group_pos
            elif order_pos != -1:
                insert_pos = order_pos
            
            if "WHERE" in sql_upper:
                # WHERE уже есть, добавляем AND перед GROUP BY / ORDER BY
                sql_query = sql_query[:insert_pos] + " AND " + " AND ".join(where_clauses) + " " + sql_query[insert_pos:]
            else:
                # WHERE нет, добавляем WHERE перед GROUP BY / ORDER BY
                sql_query = sql_query[:insert_pos] + " WHERE " + " AND ".join(where_clauses) + " " + sql_query[insert_pos:]

        logger.info(f"Metric: {metric['name']}")
        logger.info(f"SQL Query: {sql_query[:150]}...")
        logger.info(f"Params: {params}")

        # Получаем соединение из пула
        conn = pool.getconn()
        
        try:
            cursor = conn.cursor()
            cursor.execute(sql_query, params)
            rows = cursor.fetchall()
            cursor.close()
            conn.commit()
            
        except Exception as e:
            conn.rollback()
            raise e

        # Обработка результата
        if metric["type"] in ("bar", "line"):
            if not rows:
                data = []
                value = 0
            else:
                try:
                    if len(rows[0]) >= 2:
                        data = [{"x": str(r[0]), "y": float(r[1]) if r[1] is not None else 0} for r in rows]
                    else:
                        data = [{"x": str(i), "y": float(r[0]) if r[0] is not None else 0} for i, r in enumerate(rows)]
                except Exception as e:
                    logger.error(f"Data processing error: {e}")
                    data = []
            value = sum(d["y"] for d in data) if data else 0
        else:
            value = float(rows[0][0]) if rows and rows[0] and rows[0][0] is not None else 0
            data = []

        # Получаем названия для фильтров
        filter_display_names = get_filter_display_names({
            'manager_id': manager_id,
            'network_id': network_id,
            'region_id': region_id,
            'client_type': client_type
        })

        interpretation = generate_interpretation(
            metric["name"],
            value,
            0,
            f"{start_date} — {end_date}",
            {
                "region_id": region_id,
                "region_name": filter_display_names.get('region_name'),
                "manager_id": manager_id,
                "manager_name": filter_display_names.get('manager_name'),
                "network_id": network_id,
                "network_name": filter_display_names.get('network_name'),
                "client_type": client_type
            }
        )

        return jsonify({
            "data": data if metric["type"] in ("bar", "line") else value,
            "interpretation": interpretation,
            "type": metric["type"],
            "unit": metric.get("unit", ""),
            "x_label": metric.get("x_label", "Категории")
        })

    except ValueError as e:
        logger.error(f"Invalid parameter: {str(e)}")
        return jsonify({"error": f"Invalid parameter: {str(e)}"}), 400
    except Exception as e:
        logger.error(f"API error: {str(e)}")
        return jsonify({"error": str(e)}), 500
    finally:
        # ВАЖНО: всегда возвращаем соединение в пул
        if conn is not None:
            try:
                pool.putconn(conn)
            except Exception as e:
                logger.error(f"Error returning connection to pool: {e}")

@app.teardown_appcontext
def close_pool(error):
    pass

# Для запуска вручную
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
