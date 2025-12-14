import threading
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import TypeVar, Type, Callable, Optional

T = TypeVar("T")


class ServiceLifecycle(Enum):
    SINGLETON = "singleton"
    TRANSIENT = "transient"
    SCOPED = "scoped"


@dataclass
class ServiceRegistration:
    service_type: Type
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
        service_type: Type[T],
        implementation: Optional[T] = None,
        factory: Optional[Callable[[], T]] = None,
        lifecycle: ServiceLifecycle = ServiceLifecycle.SINGLETON,
    ) -> None:
        pass

    @abstractmethod
    def get(self, name: str) -> any:
        pass

    @abstractmethod
    def get_by_type(self, service_type: Type[T]) -> T:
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
        service_type: Type[T],
        implementation: Optional[T] = None,
        factory: Optional[Callable[[], T]] = None,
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

    def get_by_type(self, service_type: Type[T]) -> T:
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
