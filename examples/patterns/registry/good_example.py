from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, Type, TypeVar, Callable, List
from dataclasses import dataclass
from datetime import datetime
import threading
from enum import Enum


T = TypeVar('T')


class ServiceLifecycle(Enum):
    """Жизненный цикл сервиса"""
    SINGLETON = "singleton"
    TRANSIENT = "transient"
    SCOPED = "scoped"


@dataclass
class ServiceRegistration:
    """Регистрация сервиса"""
    service_type: Type
    implementation: Optional[Any] = None
    factory: Optional[Callable] = None
    lifecycle: ServiceLifecycle = ServiceLifecycle.SINGLETON
    dependencies: List[str] = None
    metadata: Dict[str, Any] = None


class ServiceRegistry(ABC):
    """Абстрактный реестр сервисов"""
    
    @abstractmethod
    def register(self, name: str, service_type: Type[T], implementation: Optional[T] = None, 
                factory: Optional[Callable[[], T]] = None, lifecycle: ServiceLifecycle = ServiceLifecycle.SINGLETON) -> None:
        """Регистрирует сервис"""
        pass
    
    @abstractmethod
    def get(self, name: str) -> Any:
        """Получает сервис по имени"""
        pass
    
    @abstractmethod
    def get_by_type(self, service_type: Type[T]) -> T:
        """Получает сервис по типу"""
        pass
    
    @abstractmethod
    def is_registered(self, name: str) -> bool:
        """Проверяет, зарегистрирован ли сервис"""
        pass
    
    @abstractmethod
    def unregister(self, name: str) -> bool:
        """Отменяет регистрацию сервиса"""
        pass


class ThreadSafeServiceRegistry(ServiceRegistry):
    """Потокобезопасный реестр сервисов"""
    
    def __init__(self):
        self._services: Dict[str, ServiceRegistration] = {}
        self._instances: Dict[str, Any] = {}
        self._lock = threading.RLock()
        self._metadata: Dict[str, Any] = {
            "created_at": datetime.now(),
            "version": "1.0.0"
        }
        print("[ServiceRegistry]: Реестр сервисов инициализирован")
    
    def register(self, name: str, service_type: Type[T], implementation: Optional[T] = None, 
                factory: Optional[Callable[[], T]] = None, lifecycle: ServiceLifecycle = ServiceLifecycle.SINGLETON) -> None:
        """Регистрирует сервис"""
        with self._lock:
            if name in self._services:
                print(f"[ServiceRegistry]: Сервис '{name}' уже зарегистрирован, обновляю регистрацию")
            
            registration = ServiceRegistration(
                service_type=service_type,
                implementation=implementation,
                factory=factory,
                lifecycle=lifecycle,
                metadata={"registered_at": datetime.now()}
            )
            
            self._services[name] = registration
            
            # Если это singleton и есть реализация, сохраняем экземпляр
            if lifecycle == ServiceLifecycle.SINGLETON and implementation is not None:
                self._instances[name] = implementation
            
            print(f"[ServiceRegistry]: Сервис '{name}' зарегистрирован (тип: {service_type.__name__}, жизненный цикл: {lifecycle.value})")
    
    def get(self, name: str) -> Any:
        """Получает сервис по имени"""
        with self._lock:
            if name not in self._services:
                raise ValueError(f"Сервис с именем '{name}' не найден в реестре")
            
            registration = self._services[name]
            
            # Если это singleton и экземпляр уже создан
            if registration.lifecycle == ServiceLifecycle.SINGLETON and name in self._instances:
                return self._instances[name]
            
            # Создаем новый экземпляр
            instance = self._create_instance(registration)
            
            # Сохраняем экземпляр для singleton
            if registration.lifecycle == ServiceLifecycle.SINGLETON:
                self._instances[name] = instance
            
            return instance
    
    def get_by_type(self, service_type: Type[T]) -> T:
        """Получает сервис по типу"""
        with self._lock:
            for name, registration in self._services.items():
                if registration.service_type == service_type:
                    return self.get(name)
            
            raise ValueError(f"Сервис типа '{service_type.__name__}' не найден в реестре")
    
    def is_registered(self, name: str) -> bool:
        """Проверяет, зарегистрирован ли сервис"""
        with self._lock:
            return name in self._services
    
    def unregister(self, name: str) -> bool:
        """Отменяет регистрацию сервиса"""
        with self._lock:
            if name not in self._services:
                print(f"[ServiceRegistry]: Сервис '{name}' не найден для отмены регистрации")
                return False
            
            # Удаляем экземпляр если есть
            if name in self._instances:
                del self._instances[name]
            
            del self._services[name]
            print(f"[ServiceRegistry]: Сервис '{name}' отменен")
            return True
    
    def _create_instance(self, registration: ServiceRegistration) -> Any:
        """Создает экземпляр сервиса"""
        if registration.implementation is not None:
            return registration.implementation
        
        if registration.factory is not None:
            return registration.factory()
        
        # Пытаемся создать экземпляр по умолчанию
        try:
            return registration.service_type()
        except Exception as e:
            raise ValueError(f"Не удалось создать экземпляр сервиса '{registration.service_type.__name__}': {e}")
    
    def get_all_services(self) -> Dict[str, ServiceRegistration]:
        """Возвращает все зарегистрированные сервисы"""
        with self._lock:
            return self._services.copy()
    
    def get_registry_info(self) -> Dict[str, Any]:
        """Возвращает информацию о реестре"""
        with self._lock:
            return {
                "total_services": len(self._services),
                "singleton_instances": len(self._instances),
                "metadata": self._metadata.copy(),
                "services": list(self._services.keys())
            }


# Бизнес-логика системы
class DatabaseService(ABC):
    """Абстрактный сервис базы данных"""
    
    @abstractmethod
    def connect(self) -> bool:
        pass
    
    @abstractmethod
    def execute_query(self, query: str) -> List[Dict[str, Any]]:
        pass


class PostgresDatabaseService(DatabaseService):
    """Реализация PostgreSQL"""
    
    def __init__(self):
        self.connected = False
        print("[PostgresDB]: Сервис PostgreSQL инициализирован")
    
    def connect(self) -> bool:
        self.connected = True
        print("[PostgresDB]: Подключение к PostgreSQL установлено")
        return True
    
    def execute_query(self, query: str) -> List[Dict[str, Any]]:
        if not self.connected:
            raise RuntimeError("База данных не подключена")
        
        print(f"[PostgresDB]: Выполняется запрос: {query}")
        # Симуляция выполнения запроса
        return [{"id": 1, "name": "Test User", "email": "test@example.com"}]


class MongoDatabaseService(DatabaseService):
    """Реализация MongoDB"""
    
    def __init__(self):
        self.connected = False
        print("[MongoDB]: Сервис MongoDB инициализирован")
    
    def connect(self) -> bool:
        self.connected = True
        print("[MongoDB]: Подключение к MongoDB установлено")
        return True
    
    def execute_query(self, query: str) -> List[Dict[str, Any]]:
        if not self.connected:
            raise RuntimeError("База данных не подключена")
        
        print(f"[MongoDB]: Выполняется запрос: {query}")
        # Симуляция выполнения запроса
        return [{"_id": "507f1f77bcf86cd799439011", "name": "Test User", "email": "test@example.com"}]


class EmailService(ABC):
    """Абстрактный сервис email"""
    
    @abstractmethod
    def send_email(self, to: str, subject: str, body: str) -> bool:
        pass


class SMTPEmailService(EmailService):
    """Реализация SMTP"""
    
    def __init__(self):
        print("[SMTPEmail]: Сервис SMTP инициализирован")
    
    def send_email(self, to: str, subject: str, body: str) -> bool:
        print(f"[SMTPEmail]: Отправка email на {to}: {subject}")
        return True


class SendGridEmailService(EmailService):
    """Реализация SendGrid"""
    
    def __init__(self):
        print("[SendGridEmail]: Сервис SendGrid инициализирован")
    
    def send_email(self, to: str, subject: str, body: str) -> bool:
        print(f"[SendGridEmail]: Отправка email через SendGrid на {to}: {subject}")
        return True


class CacheService(ABC):
    """Абстрактный сервис кэширования"""
    
    @abstractmethod
    def get(self, key: str) -> Optional[Any]:
        pass
    
    @abstractmethod
    def set(self, key: str, value: Any, ttl: int = 3600) -> bool:
        pass


class RedisCacheService(CacheService):
    """Реализация Redis"""
    
    def __init__(self):
        self._cache: Dict[str, Any] = {}
        print("[RedisCache]: Сервис Redis инициализирован")
    
    def get(self, key: str) -> Optional[Any]:
        print(f"[RedisCache]: Получение значения по ключу: {key}")
        return self._cache.get(key)
    
    def set(self, key: str, value: Any, ttl: int = 3600) -> bool:
        print(f"[RedisCache]: Установка значения по ключу: {key}")
        self._cache[key] = value
        return True


class MemoryCacheService(CacheService):
    """Реализация в памяти"""
    
    def __init__(self):
        self._cache: Dict[str, Any] = {}
        print("[MemoryCache]: Сервис памяти инициализирован")
    
    def get(self, key: str) -> Optional[Any]:
        print(f"[MemoryCache]: Получение значения по ключу: {key}")
        return self._cache.get(key)
    
    def set(self, key: str, value: Any, ttl: int = 3600) -> bool:
        print(f"[MemoryCache]: Установка значения по ключу: {key}")
        self._cache[key] = value
        return True


class UserService:
    """Сервис пользователей"""
    
    def __init__(self, registry: ServiceRegistry):
        self.registry = registry
        print("[UserService]: Сервис пользователей инициализирован")
    
    def get_user(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Получает пользователя по ID"""
        try:
            # Получаем сервис базы данных из реестра
            db_service = self.registry.get("database")
            
            # Получаем сервис кэширования из реестра
            cache_service = self.registry.get("cache")
            
            # Проверяем кэш
            cache_key = f"user:{user_id}"
            cached_user = cache_service.get(cache_key)
            if cached_user:
                print(f"[UserService]: Пользователь {user_id} найден в кэше")
                return cached_user
            
            # Получаем из базы данных
            query = f"SELECT * FROM users WHERE id = {user_id}"
            result = db_service.execute_query(query)
            
            if result:
                user = result[0]
                # Сохраняем в кэш
                cache_service.set(cache_key, user)
                print(f"[UserService]: Пользователь {user_id} получен из базы данных")
                return user
            
            return None
            
        except Exception as e:
            print(f"[UserService]: Ошибка при получении пользователя {user_id}: {e}")
            return None
    
    def send_notification(self, user_id: int, message: str) -> bool:
        """Отправляет уведомление пользователю"""
        try:
            # Получаем сервис email из реестра
            email_service = self.registry.get("email")
            
            # Получаем пользователя
            user = self.get_user(user_id)
            if not user:
                return False
            
            # Отправляем email
            success = email_service.send_email(
                to=user["email"],
                subject="Уведомление",
                body=message
            )
            
            print(f"[UserService]: Уведомление отправлено пользователю {user_id}")
            return success
            
        except Exception as e:
            print(f"[UserService]: Ошибка при отправке уведомления: {e}")
            return False


class OrderService:
    """Сервис заказов"""
    
    def __init__(self, registry: ServiceRegistry):
        self.registry = registry
        print("[OrderService]: Сервис заказов инициализирован")
    
    def create_order(self, user_id: int, items: List[str]) -> Optional[str]:
        """Создает заказ"""
        try:
            # Получаем сервис базы данных из реестра
            db_service = self.registry.get("database")
            
            # Получаем сервис кэширования из реестра
            cache_service = self.registry.get("cache")
            
            # Создаем заказ
            order_id = f"ORD-{datetime.now().strftime('%Y%m%d%H%M%S')}"
            order_data = {
                "id": order_id,
                "user_id": user_id,
                "items": items,
                "created_at": datetime.now().isoformat()
            }
            
            # Сохраняем в базу данных (симуляция)
            query = f"INSERT INTO orders (id, user_id, items) VALUES ('{order_id}', {user_id}, '{','.join(items)}')"
            db_service.execute_query(query)
            
            # Сохраняем в кэш
            cache_key = f"order:{order_id}"
            cache_service.set(cache_key, order_data)
            
            print(f"[OrderService]: Заказ {order_id} создан")
            return order_id
            
        except Exception as e:
            print(f"[OrderService]: Ошибка при создании заказа: {e}")
            return None


# Демонстрация использования
def main():
    print("=== Демонстрация хорошей реализации с паттерном Registry ===\n")
    
    # Создаем реестр сервисов
    registry = ThreadSafeServiceRegistry()
    
    # Регистрируем сервисы
    print("--- Регистрация сервисов ---")
    
    # Регистрируем базу данных как singleton
    postgres_db = PostgresDatabaseService()
    registry.register("database", DatabaseService, implementation=postgres_db, lifecycle=ServiceLifecycle.SINGLETON)
    
    # Регистрируем email сервис как singleton
    smtp_email = SMTPEmailService()
    registry.register("email", EmailService, implementation=smtp_email, lifecycle=ServiceLifecycle.SINGLETON)
    
    # Регистрируем кэш как singleton
    redis_cache = RedisCacheService()
    registry.register("cache", CacheService, implementation=redis_cache, lifecycle=ServiceLifecycle.SINGLETON)
    
    # Регистрируем бизнес-сервисы как transient
    registry.register("user_service", UserService, factory=lambda: UserService(registry), lifecycle=ServiceLifecycle.TRANSIENT)
    registry.register("order_service", OrderService, factory=lambda: OrderService(registry), lifecycle=ServiceLifecycle.TRANSIENT)
    
    print("\n--- Инициализация сервисов ---")
    
    # Подключаемся к базе данных
    db_service = registry.get("database")
    db_service.connect()
    
    print("\n--- Использование сервисов ---")
    
    # Получаем сервисы
    user_service = registry.get("user_service")
    order_service = registry.get("order_service")
    
    # Используем сервисы
    user = user_service.get_user(1)
    if user:
        print(f"Найден пользователь: {user}")
    
    order_id = order_service.create_order(1, ["laptop", "mouse"])
    if order_id:
        print(f"Создан заказ: {order_id}")
    
    # Отправляем уведомление
    user_service.send_notification(1, "Ваш заказ создан!")
    
    print("\n--- Информация о реестре ---")
    info = registry.get_registry_info()
    print(f"Всего сервисов: {info['total_services']}")
    print(f"Экземпляров singleton: {info['singleton_instances']}")
    print(f"Зарегистрированные сервисы: {info['services']}")
    
    print("\n--- Демонстрация смены реализации ---")
    
    # Отменяем регистрацию текущего email сервиса
    registry.unregister("email")
    
    # Регистрируем новый email сервис
    sendgrid_email = SendGridEmailService()
    registry.register("email", EmailService, implementation=sendgrid_email, lifecycle=ServiceLifecycle.SINGLETON)
    
    # Создаем новый экземпляр user_service для получения нового email сервиса
    user_service_new = registry.get("user_service")
    user_service_new.send_notification(1, "Теперь используется SendGrid!")
    
    print("\n--- Демонстрация получения по типу ---")
    
    # Получаем сервис по типу
    cache_service = registry.get_by_type(CacheService)
    cache_service.set("test_key", "test_value")
    print(f"Значение из кэша: {cache_service.get('test_key')}")


if __name__ == "__main__":
    main()


"""
Плюсы реализации с паттерном Registry:

1. Централизованное управление:
   - Все сервисы управляются в одном месте
   - Легко отслеживать зависимости
   - Простое управление жизненным циклом

2. Слабая связанность:
   - Компоненты не знают о конкретных реализациях
   - Легко заменять реализации
   - Соблюдается принцип инверсии зависимостей

3. Гибкость конфигурации:
   - Можно легко менять реализации сервисов
   - Поддержка различных жизненных циклов
   - Динамическое управление сервисами

4. Упрощение тестирования:
   - Легко мокать сервисы для тестов
   - Простое создание тестовых конфигураций
   - Изоляция тестовых зависимостей

5. Потокобезопасность:
   - Безопасное использование в многопоточной среде
   - Защита от race conditions
   - Консистентное состояние реестра

6. Управление жизненным циклом:
   - Поддержка singleton, transient, scoped
   - Автоматическое управление экземплярами
   - Оптимизация использования памяти

7. Расширяемость:
   - Легко добавлять новые сервисы
   - Простое создание фабрик сервисов
   - Поддержка метаданных сервисов

8. Отладка и мониторинг:
   - Централизованное логирование
   - Легко отслеживать использование сервисов
   - Простая диагностика проблем

9. Конфигурируемость:
   - Можно настраивать сервисы через конфигурацию
   - Поддержка различных окружений
   - Гибкое управление зависимостями

10. Производительность:
    - Кэширование экземпляров singleton
    - Ленивая инициализация сервисов
    - Оптимизация доступа к сервисам
"""
