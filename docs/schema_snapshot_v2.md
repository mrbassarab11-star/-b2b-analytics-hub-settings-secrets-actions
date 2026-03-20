# Schema Snapshot — analytics_db (реальная структура, подтверждена через information_schema)

## 🔍 Общее
- Схема: `public`
- Таблицы: 7
- Всего колонок: 38
- Уникальные первичные ключи: 7 таблиц (все — `INT`)
- Внешние ключи (FK): 5 связей (подтверждены в `pk_fk` = `FOREIGN KEY`)

---

## 🗃 Таблицы и колонки (с типами и FK)

### 1. `b2b_clients`
| Колонка         | Тип      | NOT NULL | PK/FK       | Примечание |
|-----------------|----------|----------|-------------|------------|
| client_id       | integer  | YES      | PRIMARY KEY |            |
| client_name     | text     | YES      | —           |            |
| client_type     | text     | YES      | —           | restaurant/cafe/... |
| region_id       | integer  | NO       | —           | без FK в БД (регион не в отдельной таблице) |
| contact_person  | text     | NO       | —           |            |
| email           | text     | NO       | —           |            |

> ✅ Уникальность: `client_id`  
> ⚠️ `region_id` — используется как фильтр, но **не ссылается на таблицу** (regional справочник отсутствует).

---

### 2. `director_groups`
| Колонка     | Тип      | NOT NULL | PK/FK          | Ссылка             |
|-------------|----------|----------|----------------|--------------------|
| group_id    | integer  | YES      | PRIMARY KEY    |                    |
| group_name  | text     | YES      | —              |                    |
| manager_id  | integer  | YES      | FOREIGN KEY    | → `managers.manager_id` |

---

### 3. `fact_sales_b2b` *(факт-таблица)*  
**Составной PK**: `(client_id, sku_id, sale_date)`  
**Все колонки NOT NULL**

| Колонка       | Тип      | PK/FK               | Ссылка                     |
|---------------|----------|---------------------|----------------------------|
| client_id     | integer  | PK + FK             | → `b2b_clients.client_id` |
| sku_id        | integer  | PK + FK             | → `skus.sku_id`           |
| sale_date     | date     | PK                  | —                          |
| qty           | numeric  | —                   | —                          |
| price_unit    | numeric  | —                   | —                          |
| revenue       | numeric  | —                   | —                          |
| cost_price    | numeric  | —                   | —                          |
| manager_id    | integer  | FK                  | → `managers.manager_id`   |
| network_id    | integer  | FK                  | → `networks.network_id`   |

> ✅ Вычисляемые метрики:
> - Маржа = `revenue - cost_price * qty`
> - Средний чек = `revenue / qty`
> - Доля маржи = `(revenue - cost_price * qty) / revenue`

---

### 4. `managers`
| Колонка      | Тип      | NOT NULL | PK/FK       |
|--------------|----------|----------|-------------|
| manager_id   | integer  | YES      | PRIMARY KEY |
| full_name    | text     | YES      | —           |
| email        | text     | NO       | —           |
| department   | text     | NO       | —           |

---

### 5. `networks`
| Колонка       | Тип      | NOT NULL | PK/FK       |
|---------------|----------|----------||
| network_id    | integer  | YES      | PRIMARY KEY |
| network_name  | text     | YES      | —           |

---

### 6. `skus`
| Колонка      | Тип      | NOT NULL | PK/FK       |
|--------------|----------|----------|-------------|
| sku_id       | integer  | YES      | PRIMARY KEY |
| sku_code     | text     | YES      | —           |
| sku_name     | text     | YES      | —           |
| category     | text     | NO       | —           |
| unit         | text     | NO       | —           |
| is_active    | boolean  | YES      | —           |

---

### 7. `stores`
| Колонка      | Тип      | NOT NULL | PK/FK       |
|--------------|----------|----------|-------------|
| store_id     | integer  | YES      | PRIMARY KEY |
| store_name   | text     | YES      | —           |
| address      | text     | NO       | —           |
| region_id    | integer  | NO       | —           |

> ⚠  `` и `lng` **отсутствуют в экспорте** — значит, они были удалены из таблицы (как и планировалось).  
> ✅ Подтверждено: `stores` содержит только 4 колонки — без геокоординат.

---

## 🔗 Подтверждённые внешние ключи (FK)

| Из таблицы → В таблицу | Колонка → Колонка |
|------------------------|-------------------|
| `fact_sales_b2b` → `b2b_clients` | `client_id` → `client_id` |
| `fact_sales_b2b` → `skus`         | `sku_id` → `sku_id` |
| `fact_sales_b2b` → `managers`     | `manager_id` → `manager_id` |
| `fact_sales_b2b` → `networks`     | `network_id` → `network_id` |
| `director_groups` → `managers`    | `manager_id` → `manager_id` |

> ❗ Нет FK на `region_id` — это денормализованное поле (используется для фильтрации, но не для JOIN).

---

## ✅ Возможные метрики (валидированные по данным)

| Группа | Метрика | Реализуема? | Примечание |
|--------|---------|-------------|------------|
| Выручка | Общая, по менеджерам, сетям, категориям | ✅ | `SUM(revenue)` |
| Маржа | Общая, по SKU, клиентам | ✅ | `SUM(revenue - cost_price * qty)` |
| Активность | Кол-во активных SKU (`is_active = true`) | ✅ | |
| Рост | MoM/YoY по выручке | ✅ | `DATE_TRUNC('month', sale_date)`, `LAG()` |
| Эффективность | Средний чек, маржа на клиента | ✅ | `revenue / qty`, `margin / revenue` |
| Гео-анализ | По регионам (`region_id` в clients/stores) | ✅ | без карт, но с группировкой |
| Управление | Клиенты по типу, менеджеры по нагрузке | ✅ | `COUNT(DISTINCT client_id)` |

---

> ✅ Этот файл — **единственный авторитетный источник** для KiloCode.  
> Используй его при каждом промте — и ты избежишь ошибок из-за устаревших предположений.

Готов к следующему шагу:  
➡️ Передай KiloCode этот `schema_snapshot_v2.md` + **Промт 1** (например, для `config.py`).  
Или скажи:  
> «Да, дай первый промт для KiloCode» — и я его подготовлю в оптимальном формате. 😊