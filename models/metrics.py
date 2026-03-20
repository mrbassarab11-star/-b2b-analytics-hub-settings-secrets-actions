METRICS = [
    # === CARD (агрегаты) ===
    {
        "name": "Общая выручка",
        "description": "Суммарная выручка за период",
        "sql": "SELECT SUM(f.revenue) FROM fact_sales_b2b f WHERE f.sale_date >= %s AND f.sale_date < %s",
        "type": "card",
        "unit": "₽"
    },
    {
        "name": "Общая маржа",
        "description": "Суммарная маржа (выручка − себестоимость)",
        "sql": "SELECT SUM(f.revenue - f.cost_price * f.qty) FROM fact_sales_b2b f WHERE f.sale_date >= %s AND f.sale_date < %s",
        "type": "card",
        "unit": "₽"
    },
    {
        "name": "Количество продаж",
        "description": "Число транзакций (чеков)",
        "sql": "SELECT COUNT(*) FROM fact_sales_b2b f WHERE f.sale_date >= %s AND f.sale_date < %s",
        "type": "card",
        "unit": "шт."
    },
    {
        "name": "Средний чек",
        "description": "Средняя выручка на одну транзакцию",
        "sql": "SELECT SUM(f.revenue) / NULLIF(COUNT(*), 0) FROM fact_sales_b2b f WHERE f.sale_date >= %s AND f.sale_date < %s",
        "type": "card",
        "unit": "₽"
    },
    # === BAR (группировки по категориям/срезам) ===
    {
        "name": "Выручка по категориям",
        "description": "Распределение выручки по категориям товаров",
        "sql": """
            SELECT s.category, SUM(f.revenue) AS revenue
            FROM fact_sales_b2b f
            JOIN skus s ON f.sku_id = s.sku_id
            WHERE f.sale_date >= %s AND f.sale_date < %s
            GROUP BY s.category
            ORDER BY revenue DESC
            LIMIT 10
        """,
        "type": "bar",
        "unit": "₽",
        "x_label": "Категории"
    },
    {
        "name": "Выручка по регионам",
        "description": "Выручка по географическим регионам",
        "sql": """
            SELECT r.region_name, SUM(f.revenue) AS revenue
            FROM fact_sales_b2b f
            JOIN b2b_clients c ON f.client_id = c.client_id
            JOIN stores s ON c.region_id = s.region_id
            JOIN regions r ON s.region_id = r.region_id
            WHERE f.sale_date >= %s AND f.sale_date < %s
            GROUP BY r.region_id, r.region_name
            ORDER BY revenue DESC
        """,
        "type": "bar",
        "unit": "₽",
        "x_label": "Регионы"
    },
    {
        "name": "Выручка по менеджерам",
        "description": "Выручка, закреплённая за менеджерами",
        "sql": """
            SELECT m.full_name, SUM(f.revenue) AS revenue
            FROM fact_sales_b2b f
            JOIN managers m ON f.manager_id = m.manager_id
            WHERE f.sale_date >= %s AND f.sale_date < %s
            GROUP BY m.manager_id, m.full_name
            ORDER BY revenue DESC
        """,
        "type": "bar",
        "unit": "₽",
        "x_label": "Менеджеры"
    },
    {
        "name": "Выручка по сетям",
        "description": "Выручка по розничным сетям",
        "sql": """
            SELECT n.network_name, SUM(f.revenue) AS revenue
            FROM fact_sales_b2b f
            JOIN networks n ON f.network_id = n.network_id
            WHERE f.sale_date >= %s AND f.sale_date < %s
            GROUP BY n.network_id, n.network_name
            ORDER BY revenue DESC
        """,
        "type": "bar",
        "unit": "₽",
        "x_label": "Сети"
    },
    {
        "name": "Выручка по каналам продаж",
        "description": "Распределение выручки по типам клиентов (каналам продаж)",
        "sql": """
            SELECT c.client_type, SUM(f.revenue) AS revenue
            FROM fact_sales_b2b f
            JOIN b2b_clients c ON f.client_id = c.client_id
            WHERE f.sale_date >= %s AND f.sale_date < %s
            GROUP BY c.client_type
            ORDER BY revenue DESC
        """,
        "type": "bar",
        "unit": "₽",
        "x_label": "Каналы продаж"
    },
    # === LINE (временные ряды) ===
    {
        "name": "Выручка по дням",
        "description": "Ежедневная выручка за выбранный период",
        "sql": "SELECT sale_date, SUM(revenue) AS revenue FROM fact_sales_b2b f WHERE f.sale_date >= %s AND f.sale_date < %s GROUP BY sale_date ORDER BY sale_date",
        "type": "line",
        "unit": "₽",
        "x_label": "Дата"
    },
    {
        "name": "Рост выручки (WoW)",
        "description": "Еженедельная выручка (сравнение с предыдущей неделей)",
        "sql": """
            SELECT TO_CHAR(f.sale_date, 'IYYY-IW') AS week, SUM(f.revenue) AS revenue
            FROM fact_sales_b2b f
            WHERE f.sale_date >= %s AND f.sale_date < %s
            GROUP BY TO_CHAR(f.sale_date, 'IYYY-IW')
            ORDER BY week
        """,
        "type": "line",
        "unit": "₽",
        "x_label": "Недели"
    },
    {
        "name": "Количество активных SKU (MoM)",
        "description": "Количество уникальных SKU в продажах по месяцам",
        "sql": """
            SELECT TO_CHAR(f.sale_date, 'YYYY-MM') AS month, COUNT(DISTINCT f.sku_id) AS sku_count
            FROM fact_sales_b2b f
            WHERE f.sale_date >= %s AND f.sale_date < %s
            GROUP BY TO_CHAR(f.sale_date, 'YYYY-MM')
            ORDER BY month
        """,
        "type": "line",
        "unit": "шт.",
        "x_label": "Месяцы"
    }
]
