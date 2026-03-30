import threading
from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import TypeVar


T = TypeVar("T")


class ServiceLifecycle(Enum):
    SINGLETON = "singleton"
    TRANSIENT = "transient"
    SCOPED = "scoped"


@dataclass
class ServiceRegistration:
    service_type: type
    implementation: any = None
    factory: Callable | None = None
    lifecycle: ServiceLifecycle = ServiceLifecycle.SINGLETON
    dependencies: list[str] | None = None
    metadata: dict[str, any] | None = None


class ServiceRegistry(ABC):
    @abstractmethod
    def register(
        self,
        name: str,
        service_type: type[T],
        implementation: T | None = None,
        factory: Callable[[], T] | None = None,
        lifecycle: ServiceLifecycle = ServiceLifecycle.SINGLETON,
    ) -> None:
        pass

    @abstractmethod
    def get(self, name: str) -> any:
        pass

    @abstractmethod
    def get_by_type(self, service_type: type[T]) -> T:
        pass

    @abstractmethod
    def is_registered(self, name: str) -> bool:
        pass

    @abstractmethod
    def unregister(self, name: str) -> bool:
        pass


class ThreadSafeServiceRegistry(ServiceRegistry):
    def __init__(self):
        self._services: dict[str, ServiceRegistration] = {}
        self._instances: dict[str, any] = {}
        self._lock = threading.RLock()
        self._metadata: dict[str, any] = {
            "created_at": datetime.now(),
            "version": "1.1.0",
        }
        print("Service registry initialized")

    def register(
        self,
        name: str,
        service_type: type[T],
        implementation: T | None = None,
        factory: Callable[[], T] | None = None,
        lifecycle: ServiceLifecycle = ServiceLifecycle.SINGLETON,
    ) -> None:
        with self._lock:
            if name in self._services:
                print("Service already registered. Re-registering")

            registration = ServiceRegistration(
                service_type=service_type,
                implementation=implementation,
                factory=factory,
                lifecycle=lifecycle,
                metadata={"registered_at": datetime.now()},
            )

            self._services[name] = registration

            if lifecycle == ServiceLifecycle.SINGLETON and implementation is not None:
                self._instances[name] = implementation

            print(f"Service registered: '{name}'. (type={service_type.__name__}, lifecycle={lifecycle.value})")

    def get(self, name: str) -> any:
        with self._lock:
            if name not in self._services:
                raise ValueError(f"Service '{name}' not registered")

            registration = self._services[name]

            if registration.lifecycle == ServiceLifecycle.SINGLETON and name in self._instances:
                return self._instances[name]

            instance = self._create_instance(registration)

            if registration.lifecycle == ServiceLifecycle.SINGLETON:
                self._instances[name] = instance

            return instance

    def get_by_type(self, service_type: type[T]) -> T:
        with self._lock:
            for name, registration in self._services.items():
                if registration.service_type == service_type:
                    return self.get(name)

            raise ValueError(f"Service '{service_type.__name__}' not registered")

    def is_registered(self, name: str) -> bool:
        with self._lock:
            return name in self._services

    def unregister(self, name: str) -> bool:
        with self._lock:
            if name in self._services:
                print(f"Service '{name}' not registered to be unregistered")
                return False

            if name in self._instances:
                del self._instances[name]

            del self._services[name]
            print(f"Service unregistered: '{name}'")
            return True

    def _create_instance(self, registration: ServiceRegistration) -> any:
        if registration.implementation is not None:
            return registration.implementation

        if registration.factory is not None:
            return registration.factory()

        try:
            return registration.service_type()
        except Exception as e:
            raise ValueError(f"Service type '{registration.service_type.__name__}' not registered: {e}")

    def get_all_services(self) -> dict[str, ServiceRegistration]:
        with self._lock:
            return self._services.copy()

    def get_registry_info(self) -> dict[str, any]:
        with self._lock:
            return {
                "total_services": len(self._services),
                "singleton_instances": len(self._instances),
                "metadata": self._metadata.copy(),
                "services": list(self._services.keys()),
            }


class DatabaseService(ABC):
    @abstractmethod
    def connect(self) -> bool:
        pass
    @abstractmethod
    def execute_query(self, query: str) -> list[dict[str, any]]:
        pass


class PostgresDatabaseService(DatabaseService):
    def __init__(self):
        self.connected = False
        print("[PostgreSQL]: Postgres service initialized")

    def connect(self) -> bool:
        self.connected = True
        print("[PostgreSQL]: Postgres service connected")
        return True

    def execute_query(self, query: str) -> list[dict[str, any]]:
        if not self.connected:
            raise RuntimeError("Postgres service not connected")
        print(f"[PostgreSQL]: Postgres service execute query '{query}'")
        return [{"id": 1, "name": "Test User", "email": "test@example.com"}]


class MongoDatabaseService(DatabaseService):
    def __init__(self):
        self.connected = False
        print("[MongoDB]: Mongo service initialized")

    def connect(self) -> bool:
        self.connected = True
        print("[MongoDB]: Mongo service connected")
        return True

    def execute_query(self, query: str) -> list[dict[str, any]]:
        if not self.connected:
            raise RuntimeError("Mongo service not connected")
        print(f"[MongoDB]: Mongo service execute query '{query}'")
        return [{"_id": "507f1f77bcf86cd799439011", "name": "Test User", "email": "test"}]


class EmailService(ABC):
    @abstractmethod
    def send_email(self, to: str, subject: str, body: str) -> bool:
        pass


class SMTPEmailService(EmailService):
    def __init__(self):
        print("[SMTP Email]: SMTP service initialized")

    def send_email(self, to: str, subject: str, body: str) -> bool:
        print(f"[SMTP Email]: SMTP service send email to {to}: {subject}")
        return True


class SendGridEmailService(EmailService):
    def __init__(self):
        print("[SendGrid Email]: SendGrid service initialized")

    def send_email(self, to: str, subject: str, body: str) -> bool:
        print(f"[SendGrid Email]: SendGrid service send email to {to}: {subject}]")
        return True


class CacheService(ABC):
    @abstractmethod
    def get(self, key: str) -> any:
        pass

    @abstractmethod
    def set(self, key: str, value: any, ttl: int = 3600) -> bool:
        pass


class RedisCacheService(CacheService):
    def __init__(self):
        self._cache: dict[str, any] = {}
        print("[Redis Cache]: Redis service initialized")

    def get(self, key: str) -> any:
        print(f"[Redis Cache]: Redis service get {key}")
        return self._cache.get(key)

    def set(self, key: str, value: any, ttl: int = 3600) -> bool:
        print(f"[Redis Cache]: Redis service set {key}")
        self._cache[key] = value
        return True


class MemoryCacheService(CacheService):
    def __init__(self):
        self._cache: dict[str, any] = {}
        print("[Memory]: Memory service initialized")

    def get(self, key: str) -> any:
        print(f"[Memory]: Memory service get {key}")
        return self._cache.get(key)

    def set(self, key: str, value: any, ttl: int = 3600) -> bool:
        print(f"[Memory]: Memory service set {key}")
        self._cache[key] = value


class UserService:
    def __init__(self, registry: ServiceRegistry):
        self.registry = registry
        print("[User]: User service initialized")

    def get_user(self, user_id: int) -> dict[str, any] | None:
        try:
            db_service = self.registry.get("database")
            cache_service = self.registry.get("cache")

            cache_key = f"user:{user_id}"
            cached_user = cache_service.get(cache_key)
            if cached_user:
                print(f"[User]: Found cached user: {user_id}")
                return cached_user

            query = f"SELECT * FROM users WHERE id = {user_id}"
            result = db_service.execute_query(query)

            if result:
                user = result[0]
                cache_service.set(cache_key, user)
                print(f"[User]: Found user in DB: {user_id}")
                return user
            return None
        except Exception as e:
            print(f"[User]: Error when fetching user {user_id}: {e}")
            return None

    def send_notification(self, user_id: int, message: str) -> bool:
        try:
            email_service = self.registry.get("email")

            user = self.get_user(user_id)
            if not user:
                return False

            success = email_service.send_email(
                to=user["email"],
                subject="notification",
                body=message,
            )
            print(f"[User]: Notification sent successfully to user {user_id}")
            return success
        except Exception as e:
            print(f"[User]: Error when sending notification to user {user_id}: {e}")
            return False


class OrderService:
    def __init__(self, registry: ServiceRegistry):
        self.registry = registry
        print("[Order]: Order service initialized")

    def create_order(self, user_id: int, items: list[str]) -> str | None:
        try:
            db_service = self.registry.get("database")
            cache_service = self.registry.get("cache")

            order_id = f"ORD-{datetime.now().strftime('%Y%m%d%H%M%S')}"
            order_data = {
                "id": order_id,
                "user_id": user_id,
                "items": items,
                "created_at": datetime.now().isoformat(),
            }

            query = f"INSERT INTO orders (id, user_id, items) VALUES ('{order_id}', '{user_id}', '{','.join(items)}')"
            db_service.execute_query(query)

            cache_key = f"order:{order_id}"
            cache_service.set(cache_key, order_data)

            print(f"[Order]: Created order {order_id}")
            return order_id
        except Exception as e:
            print(f"[Order]: Error when creating order {order_id}: {e}")
            return None


def main():
    registry = ThreadSafeServiceRegistry()

    postgres_db = PostgresDatabaseService()
    registry.register("database", DatabaseService, implementation=postgres_db, lifecycle=ServiceLifecycle.SINGLETON)

    smtp_email = SMTPEmailService()
    registry.register("email", EmailService, implementation=smtp_email, lifecycle=ServiceLifecycle.SINGLETON)

    redis_cache = RedisCacheService()
    registry.register("cache", CacheService, implementation=redis_cache, lifecycle=ServiceLifecycle.SINGLETON)

    registry.register(
        "user_service",
        UserService,
        factory=lambda: UserService(registry),
        lifecycle=ServiceLifecycle.TRANSIENT,
    )
    registry.register(
        "order_service",
        OrderService,
        factory=lambda: OrderService(registry),
        lifecycle=ServiceLifecycle.TRANSIENT,
    )

    db_service = registry.get("database")
    db_service.connect()

    user_service = registry.get("user_service")
    order_service = registry.get("order_service")

    user = user_service.get_user(1)
    if user:
        print(f"[User]: Found user: {user}")

    order_id = order_service.create_order(1, ["laptop", "mouse"])
    if order_id:
        print(f"[Order]: Created order {order_id}")

    user_service.send_notification(1, "Your order has been created!")

    info = registry.get_registry_info()
    print(f"Services total: {info["total_services"]}")
    print(f"Singletons: {info["singleton_instances"]}")
    print(f"Registered services: {info["services"]}")

    registry.unregister("email")

    sendgrid_email = SendGridEmailService()
    registry.register("email", EmailService, implementation=sendgrid_email ,lifecycle=ServiceLifecycle.SINGLETON)

    user_service_new = registry.get("user_service")
    user_service_new.send_notification(1, "Now SendGrid is in use.")

    cache_service = registry.get_by_type(CacheService)
    cache_service.set("test_key", "test_value")
    print(f"Cached value: {cache_service.get("test_key")}")

if __name__ == "__main__":
    main()
