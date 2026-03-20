-- 1. Удаляем старую таблицу (если есть)
DROP TABLE IF EXISTS regions;

-- 2. Создаём новую
CREATE TABLE regions (
    region_id INTEGER PRIMARY KEY,
    region_name TEXT NOT NULL,
    store_count INTEGER NOT NULL DEFAULT 0
);

-- 3. Заполняем из stores (где есть "г. ")
INSERT INTO regions (region_id, region_name, store_count)
SELECT 
    region_id,
    'г. ' || TRIM(SUBSTRING(address FROM POSITION('г. ' IN address) + 3)),
    COUNT(*)
FROM stores
WHERE address LIKE '%г. %'
GROUP BY region_id, SUBSTRING(address FROM POSITION('г. ' IN address) + 3);

-- 4. Добавляем остальные region_id (без "г. ")
INSERT INTO regions (region_id, region_name, store_count)
SELECT 
    region_id,
    'Регион ' || region_id,
    COUNT(*)
FROM stores
WHERE region_id NOT IN (SELECT region_id FROM regions)
GROUP BY region_id
ON CONFLICT (region_id) DO UPDATE SET
    region_name = EXCLUDED.region_name,
    store_count = EXCLUDED.store_count;

-- 5. Обновляем store_count для всех (гарантируем актуальность)
UPDATE regions r
SET store_count = (
    SELECT COUNT(*) FROM stores s WHERE s.region_id = r.region_id
);

-- 6. Индекс (опционально, но рекомендуется)
CREATE INDEX idx_regions_id ON regions(region_id);

-- 7. Проверка
SELECT * FROM regions ORDER BY region_id;

-- 8. Пример: сколько магазинов в "г. Москва"?
SELECT r.region_name, r.store_count
FROM regions r
WHERE r.region_name LIKE 'г. %'
ORDER BY r.store_count DESC;