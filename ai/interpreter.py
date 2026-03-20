import os
import json
from dotenv import load_dotenv
import requests

# Загрузка переменных окружения
load_dotenv()

# Получение переменных из .env
LLM_API_KEY = os.getenv("LLM_API_KEY")
LLM_MODEL = os.getenv("LLM_MODEL")

def format_filters(filters):
    """
    Форматирует фильтры для вывода в интерпретацию
    
    Args:
        filters (dict): Словарь с фильтрами (ID и названия)
        
    Returns:
        str: Отформатированная строка с названиями фильтров
    """
    if not filters or all(v is None for v in filters.values()):
        return "Фильтры не применены"
    
    parts = []
    
    # Используем названия, если они есть, иначе ID
    if filters.get('manager_name'):
        parts.append(f"Менеджер: {filters['manager_name']}")
    elif filters.get('manager_id'):
        parts.append(f"Менеджер ID: {filters['manager_id']}")
    
    if filters.get('region_name'):
        parts.append(f"Регион: {filters['region_name']}")
    elif filters.get('region_id'):
        parts.append(f"Регион ID: {filters['region_id']}")
    
    if filters.get('network_name'):
        parts.append(f"Сеть: {filters['network_name']}")
    elif filters.get('network_id'):
        parts.append(f"Сеть ID: {filters['network_id']}")
    
    if filters.get('client_type'):
        parts.append(f"Тип клиента: {filters['client_type']}")
    
    return "; ".join(parts) if parts else "Фильтры не применены"

def generate_interpretation(metric_name, value, prev_value, period, filters):
    """
    Генерирует интерпретацию метрики с помощью LLM
    
    Args:
        metric_name (str): Название метрики
        value: Текущее значение метрики
        prev_value: Предыдущее значение метрики
        period (str): Период анализа
        filters (dict): Фильтры, примененные к метрике
        
    Returns:
        str: Интерпретация метрики
    """
    if not LLM_API_KEY or not LLM_MODEL:
        return "AI: Не удалось сгенерировать интерпретацию. Проверьте API-ключ."
    
    # Преобразуем фильтры в названия
    filters_formatted = format_filters(filters)
    
    # Форматируем значение
    if isinstance(value, (int, float)):
        if value > 1000000:
            value_formatted = f"{value/1000000:.2f}M"
        elif value > 1000:
            value_formatted = f"{value/1000:.2f}K"
        else:
            value_formatted = f"{value:.2f}"
    else:
        value_formatted = str(value)
    
    # Формируем prompt для LLM
    prompt = f"""Проанализируй следующую бизнес-метрику и предоставь краткую (до 150 слов) деловую интерпретацию на русском языке в 1-2 предложениях без технических терминов:

Метрика: {metric_name}
Значение: {value_formatted}
Период: {period}
Фильтры: {filters_formatted}

Напиши интерпретацию, которая поможет бизнес-пользователю понять, что происходит с этой метрикой."""

    headers = {
        "Authorization": f"Bearer {LLM_API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": LLM_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.3
    }
    
    try:
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers=headers,
            json=payload,
            timeout=10
        )
        
        if response.status_code in [401, 429]:
            return "AI: Не удалось сгенерировать интерпретацию. Проверьте API-ключ."
        
        response.raise_for_status()
        result = response.json()
        return result["choices"][0]["message"]["content"].strip()
        
    except requests.exceptions.RequestException:
        return "AI: Не удалось сгенерировать интерпретацию. Проверьте API-ключ."
    except (KeyError, json.JSONDecodeError):
        return "AI: Не удалось сгенерировать интерпретацию. Проверьте API-ключ."
