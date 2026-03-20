import unittest
import psycopg2
from config import Config
from models.metrics import METRICS

class TestBasic(unittest.TestCase):
    
    def test_db_connection(self):
        """Тест подключения к PostgreSQL через psycopg2"""
        try:
            connection = psycopg2.connect(
                host=Config.DB_HOST,
                port=Config.DB_PORT,
                database=Config.DB_NAME,
                user=Config.DB_USER,
                password=Config.DB_PASS
            )
            connection.close()
            self.assertTrue(True)
        except Exception as e:
            self.fail(f"Не удалось подключиться к базе данных: {e}")
    
    def test_metrics_sql_syntax(self):
        """Тест синтаксической корректности SQL запросов в метриках"""
        try:
            connection = psycopg2.connect(
                host=Config.DB_HOST,
                port=Config.DB_PORT,
                database=Config.DB_NAME,
                user=Config.DB_USER,
                password=Config.DB_PASS
            )
            cursor = connection.cursor()
            
            # Проверяем каждый SQL запрос в метриках
            for i, metric in enumerate(METRICS):
                sql = metric["sql"]
                # Используем EXPLAIN для проверки синтаксиса без выполнения реальных запросов
                explain_query = f"EXPLAIN {sql}"
                
                # Для запросов без параметров добавляем заглушки
                if 'sale_date' in sql:
                    try:
                        cursor.execute(explain_query, ('2023-01-01', '2023-01-02'))
                    except Exception:
                        # Если есть ошибка, пробуем без параметров
                        cursor.execute(explain_query)
                else:
                    try:
                        cursor.execute(explain_query)
                    except Exception:
                        # Если есть ошибка, пробуем с заглушечными параметрами
                        if '%s' in sql:
                            # Пробуем с пустыми параметрами
                            cursor.execute(explain_query, ())
                        else:
                            raise
                        
            cursor.close()
            connection.close()
            self.assertTrue(True)
            
        except Exception as e:
            self.fail(f"Ошибка при проверке синтаксиса SQL в метриках: {e}")

if __name__ == '__main__':
    unittest.main()