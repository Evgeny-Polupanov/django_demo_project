from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum
from typing import Callable


class EventType(Enum):
    MOTION = "motion"
    TEMPERATURE_CHANGE = "temperature_change"
    MOVIE_THEATER = "movie_theater"
    ALARM = "alarm"


@dataclass
class Event:
    event_type: EventType
    sender_id: int
    data: dict
    room: str | None = None
    zone: str | None = None


class Mediator(ABC):
    @abstractmethod
    def notify(self, event: Event) -> None:
        pass


class Component(ABC):
    def __init__(self, component_id: int, metadata: dict | None = None):
        self.component_id = component_id
        self.metadata = metadata or {}

    @abstractmethod
    def get_supported_events(self) -> dict[EventType, Callable]:
        """
        Возвращает словарь поддерживаемых событий и их обработчиков.
        Ключ - тип события, значение - метод-обработчик.
        """
        pass


class ComponentRegistry:
    """Реестр для регистрации и получения компонентов умного дома."""

    def __init__(self):
        self._components: dict[str, Component] = {}
        print("[ComponentRegistry]: Реестр компонентов инициализирован")

    def register(self, name: str, component: Component) -> None:
        """Регистрирует компонент по имени."""
        if name in self._components:
            print(f"[ComponentRegistry]: Компонент '{name}' уже зарегистрирован, обновляю регистрацию")
        self._components[name] = component
        print(f"[ComponentRegistry]: Компонент '{name}' зарегистрирован (ID: {component.component_id})")

    def get(self, name: str) -> Component:
        """Получает компонент по имени."""
        if name not in self._components:
            raise ValueError(f"Компонент с именем '{name}' не найден в реестре")
        return self._components[name]

    def get_all(self) -> dict[str, Component]:
        """Возвращает все зарегистрированные компоненты."""
        return self._components.copy()

    def get_by_type(self, component_type: type[Component]) -> list[Component]:
        """Получает все компоненты указанного типа."""
        return [comp for comp in self._components.values() if isinstance(comp, component_type)]

    def unregister(self, name: str) -> bool:
        """Отменяет регистрацию компонента."""
        if name not in self._components:
            print(f"[ComponentRegistry]: Компонент '{name}' не найден для отмены регистрации")
            return False
        del self._components[name]
        print(f"[ComponentRegistry]: Компонент '{name}' отменен")
        return True

