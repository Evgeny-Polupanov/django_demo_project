"""
Простые реализации паттерна Proxy для различных сценариев:

1. Контроль доступа (Protection Proxy)
2. Ленивая инициализация (Virtual Proxy)
3. Кэширование (Cache Proxy)
"""

from typing import Optional, Callable, Any
from functools import wraps
import time


# ============================================================================
# 1. ПРОСТАЯ РЕАЛИЗАЦИЯ: КОНТРОЛЬ ДОСТУПА (Protection Proxy)
# ============================================================================

class RealService:
    """Реальный сервис, к которому нужен контроль доступа"""
    
    def sensitive_operation(self) -> str:
        """Чувствительная операция"""
        return "Выполнена чувствительная операция"
    
    def public_operation(self) -> str:
        """Публичная операция"""
        return "Выполнена публичная операция"


class ProtectionProxy:
    """Прокси для контроля доступа"""
    
    def __init__(self, real_service: RealService, user_role: str):
        self._real_service = real_service
        self._user_role = user_role
    
    def _check_access(self, operation: str) -> bool:
        """Проверка доступа к операции"""
        # Только администраторы могут выполнять чувствительные операции
        if operation == "sensitive" and self._user_role != "admin":
            return False
        return True
    
    def sensitive_operation(self) -> str:
        """Доступ к чувствительной операции с проверкой"""
        if not self._check_access("sensitive"):
            raise PermissionError(f"Доступ запрещен для роли '{self._user_role}'")
        return self._real_service.sensitive_operation()
    
    def public_operation(self) -> str:
        """Доступ к публичной операции"""
        return self._real_service.public_operation()


# ============================================================================
# 2. ПРОСТАЯ РЕАЛИЗАЦИЯ: ЛЕНИВАЯ ИНИЦИАЛИЗАЦИЯ (Virtual Proxy)
# ============================================================================

class ExpensiveResource:
    """Дорогой ресурс, который нужно загружать лениво"""
    
    def __init__(self, resource_id: str):
        print(f"[ExpensiveResource] Загрузка ресурса {resource_id}...")
        time.sleep(0.3)  # Имитация медленной загрузки
        self.resource_id = resource_id
        self.data = f"Данные ресурса {resource_id}"
        print(f"[ExpensiveResource] Ресурс {resource_id} загружен")
    
    def get_data(self) -> str:
        """Получить данные ресурса"""
        return self.data


class VirtualProxy:
    """Прокси для ленивой инициализации"""
    
    def __init__(self, resource_id: str, resource_factory: Callable[[str], ExpensiveResource]):
        self._resource_id = resource_id
        self._resource_factory = resource_factory
        self._resource: Optional[ExpensiveResource] = None
        print(f"[VirtualProxy] Создан прокси для ресурса {resource_id} (ресурс еще не загружен)")
    
    def _ensure_loaded(self):
        """Обеспечивает загрузку ресурса при первом обращении"""
        if self._resource is None:
            self._resource = self._resource_factory(self._resource_id)
    
    def get_data(self) -> str:
        """Получить данные (ленивая загрузка)"""
        self._ensure_loaded()
        return self._resource.get_data()
    
    def __getattr__(self, name: str):
        """Перехватывает обращение к атрибутам ресурса"""
        self._ensure_loaded()
        return getattr(self._resource, name)


# ============================================================================
# 3. ПРОСТАЯ РЕАЛИЗАЦИЯ: КЭШИРОВАНИЕ (Cache Proxy)
# ============================================================================

class DataService:
    """Сервис для получения данных (имитация медленного API)"""
    
    def fetch_data(self, key: str) -> str:
        """Получить данные по ключу (медленная операция)"""
        print(f"[DataService] Запрос данных для ключа '{key}' (медленная операция)...")
        time.sleep(0.2)  # Имитация медленного запроса
        return f"Данные для ключа '{key}'"


class CacheProxy:
    """Прокси для кэширования результатов"""
    
    def __init__(self, data_service: DataService):
        self._data_service = data_service
        self._cache: dict[str, str] = {}
        print("[CacheProxy] Создан прокси с кэшированием")
    
    def fetch_data(self, key: str) -> str:
        """Получить данные с кэшированием"""
        if key in self._cache:
            print(f"[CacheProxy] Данные для '{key}' найдены в кэше")
            return self._cache[key]
        
        print(f"[CacheProxy] Данные для '{key}' не в кэше, запрос к сервису...")
        data = self._data_service.fetch_data(key)
        self._cache[key] = data
        print(f"[CacheProxy] Данные для '{key}' сохранены в кэш")
        return data
    
    def clear_cache(self):
        """Очистить кэш"""
        self._cache.clear()
        print("[CacheProxy] Кэш очищен")
    
    def get_cache_stats(self) -> dict:
        """Получить статистику кэша"""
        return {
            "cached_keys": list(self._cache.keys()),
            "cache_size": len(self._cache)
        }


# ============================================================================
# ДЕМОНСТРАЦИЯ ИСПОЛЬЗОВАНИЯ
# ============================================================================

def demo_protection_proxy():
    """Демонстрация прокси для контроля доступа"""
    print("=" * 60)
    print("1. ПРОКСИ ДЛЯ КОНТРОЛЯ ДОСТУПА")
    print("=" * 60)
    
    real_service = RealService()
    
    # Администратор имеет полный доступ
    print("\nАдминистратор:")
    admin_proxy = ProtectionProxy(real_service, "admin")
    print(f"  Публичная операция: {admin_proxy.public_operation()}")
    print(f"  Чувствительная операция: {admin_proxy.sensitive_operation()}")
    
    # Обычный пользователь имеет ограниченный доступ
    print("\nОбычный пользователь:")
    user_proxy = ProtectionProxy(real_service, "user")
    print(f"  Публичная операция: {user_proxy.public_operation()}")
    try:
        user_proxy.sensitive_operation()
    except PermissionError as e:
        print(f"  Ошибка: {e}")
    print()


def demo_virtual_proxy():
    """Демонстрация прокси для ленивой инициализации"""
    print("=" * 60)
    print("2. ПРОКСИ ДЛЯ ЛЕНИВОЙ ИНИЦИАЛИЗАЦИИ")
    print("=" * 60)
    
    # Создаем прокси (ресурс еще не загружен)
    print("\nСоздание прокси (ресурс еще не загружен):")
    proxy = VirtualProxy("resource_1", ExpensiveResource)
    
    # Первое обращение - происходит загрузка
    print("\nПервое обращение (загрузка ресурса):")
    data = proxy.get_data()
    print(f"  Данные: {data}")
    
    # Второе обращение - ресурс уже загружен
    print("\nВторое обращение (ресурс уже в памяти):")
    data = proxy.get_data()
    print(f"  Данные: {data}")
    print()


def demo_cache_proxy():
    """Демонстрация прокси для кэширования"""
    print("=" * 60)
    print("3. ПРОКСИ ДЛЯ КЭШИРОВАНИЯ")
    print("=" * 60)
    
    data_service = DataService()
    cache_proxy = CacheProxy(data_service)
    
    # Первый запрос - данные загружаются
    print("\nПервый запрос (загрузка данных):")
    result1 = cache_proxy.fetch_data("key1")
    print(f"  Результат: {result1}")
    
    # Второй запрос с тем же ключом - данные из кэша
    print("\nВторой запрос с тем же ключом (из кэша):")
    result2 = cache_proxy.fetch_data("key1")
    print(f"  Результат: {result2}")
    
    # Запрос с другим ключом - данные загружаются
    print("\nЗапрос с другим ключом (загрузка данных):")
    result3 = cache_proxy.fetch_data("key2")
    print(f"  Результат: {result3}")
    
    # Статистика кэша
    print("\nСтатистика кэша:")
    stats = cache_proxy.get_cache_stats()
    print(f"  Ключи в кэше: {stats['cached_keys']}")
    print(f"  Размер кэша: {stats['cache_size']}")
    print()


def main():
    """Главная функция для демонстрации всех примеров"""
    demo_protection_proxy()
    demo_virtual_proxy()
    demo_cache_proxy()


if __name__ == "__main__":
    main()

