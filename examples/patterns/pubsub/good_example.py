from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Dict, List, Callable, Any, Optional
from dataclasses import dataclass
from datetime import datetime
import threading
import queue
import time


@dataclass
class Event:
    """Базовый класс для событий"""
    event_type: str
    data: Any
    timestamp: datetime
    source: str


class EventBus(ABC):
    """Абстрактная шина событий"""
    
    @abstractmethod
    def subscribe(self, event_type: str, callback: Callable[[Event], None]) -> None:
        """Подписывается на событие определенного типа"""
        pass
    
    @abstractmethod
    def unsubscribe(self, event_type: str, callback: Callable[[Event], None]) -> None:
        """Отписывается от события"""
        pass
    
    @abstractmethod
    def publish(self, event: Event) -> None:
        """Публикует событие"""
        pass


class SynchronousEventBus(EventBus):
    """Синхронная шина событий"""
    
    def __init__(self):
        self._subscribers: Dict[str, List[Callable[[Event], None]]] = {}
        self._lock = threading.RLock()
        print("[EventBus]: Синхронная шина событий создана")
    
    def subscribe(self, event_type: str, callback: Callable[[Event], None]) -> None:
        """Подписывается на событие определенного типа"""
        with self._lock:
            if event_type not in self._subscribers:
                self._subscribers[event_type] = []
            self._subscribers[event_type].append(callback)
            print(f"[EventBus]: Подписчик добавлен на событие '{event_type}'")
    
    def unsubscribe(self, event_type: str, callback: Callable[[Event], None]) -> None:
        """Отписывается от события"""
        with self._lock:
            if event_type in self._subscribers:
                try:
                    self._subscribers[event_type].remove(callback)
                    print(f"[EventBus]: Подписчик удален с события '{event_type}'")
                except ValueError:
                    print(f"[EventBus]: Подписчик не найден для события '{event_type}'")
    
    def publish(self, event: Event) -> None:
        """Публикует событие синхронно"""
        with self._lock:
            event_type = event.event_type
            if event_type in self._subscribers:
                print(f"[EventBus]: Публикуется событие '{event_type}' от {event.source}")
                for callback in self._subscribers[event_type]:
                    try:
                        callback(event)
                    except Exception as e:
                        print(f"[EventBus]: Ошибка в обработчике события '{event_type}': {e}")


class AsynchronousEventBus(EventBus):
    """Асинхронная шина событий"""
    
    def __init__(self):
        self._subscribers: Dict[str, List[Callable[[Event], None]]] = {}
        self._event_queue: queue.Queue = queue.Queue()
        self._lock = threading.RLock()
        self._worker_thread = threading.Thread(target=self._process_events, daemon=True)
        self._running = True
        self._worker_thread.start()
        print("[EventBus]: Асинхронная шина событий создана")
    
    def subscribe(self, event_type: str, callback: Callable[[Event], None]) -> None:
        """Подписывается на событие определенного типа"""
        with self._lock:
            if event_type not in self._subscribers:
                self._subscribers[event_type] = []
            self._subscribers[event_type].append(callback)
            print(f"[EventBus]: Подписчик добавлен на событие '{event_type}'")
    
    def unsubscribe(self, event_type: str, callback: Callable[[Event], None]) -> None:
        """Отписывается от события"""
        with self._lock:
            if event_type in self._subscribers:
                try:
                    self._subscribers[event_type].remove(callback)
                    print(f"[EventBus]: Подписчик удален с события '{event_type}'")
                except ValueError:
                    print(f"[EventBus]: Подписчик не найден для события '{event_type}'")
    
    def publish(self, event: Event) -> None:
        """Публикует событие асинхронно"""
        self._event_queue.put(event)
        print(f"[EventBus]: Событие '{event.event_type}' добавлено в очередь")
    
    def _process_events(self) -> None:
        """Обрабатывает события в отдельном потоке"""
        while self._running:
            try:
                event = self._event_queue.get(timeout=1)
                with self._lock:
                    event_type = event.event_type
                    if event_type in self._subscribers:
                        print(f"[EventBus]: Обрабатывается событие '{event_type}' от {event.source}")
                        for callback in self._subscribers[event_type]:
                            try:
                                callback(event)
                            except Exception as e:
                                print(f"[EventBus]: Ошибка в обработчике события '{event_type}': {e}")
                self._event_queue.task_done()
            except queue.Empty:
                continue
    
    def stop(self) -> None:
        """Останавливает обработку событий"""
        self._running = False
        self._worker_thread.join()


# Бизнес-логика системы
class OrderService:
    """Сервис заказов - издатель событий"""
    
    def __init__(self, event_bus: EventBus):
        self.event_bus = event_bus
        self.orders: Dict[str, dict] = {}
        print("[OrderService]: Сервис заказов инициализирован")
    
    def create_order(self, order_data: dict) -> str:
        """Создает новый заказ"""
        order_id = f"ORD-{len(self.orders) + 1}"
        order = {
            "id": order_id,
            "customer_id": order_data["customer_id"],
            "customer_email": order_data["customer_email"],
            "items": order_data["items"],
            "total_amount": order_data["total_amount"],
            "status": "created",
            "created_at": datetime.now()
        }
        
        self.orders[order_id] = order
        print(f"[OrderService]: Заказ {order_id} создан")
        
        # Публикуем событие создания заказа
        event = Event(
            event_type="order_created",
            data=order,
            timestamp=datetime.now(),
            source="OrderService"
        )
        self.event_bus.publish(event)
        
        return order_id
    
    def confirm_order(self, order_id: str) -> bool:
        """Подтверждает заказ"""
        if order_id not in self.orders:
            print(f"[OrderService]: Заказ {order_id} не найден")
            return False
        
        self.orders[order_id]["status"] = "confirmed"
        print(f"[OrderService]: Заказ {order_id} подтвержден")
        
        # Публикуем событие подтверждения заказа
        event = Event(
            event_type="order_confirmed",
            data=self.orders[order_id],
            timestamp=datetime.now(),
            source="OrderService"
        )
        self.event_bus.publish(event)
        
        return True
    
    def cancel_order(self, order_id: str, reason: str) -> bool:
        """Отменяет заказ"""
        if order_id not in self.orders:
            print(f"[OrderService]: Заказ {order_id} не найден")
            return False
        
        self.orders[order_id]["status"] = "cancelled"
        self.orders[order_id]["cancellation_reason"] = reason
        print(f"[OrderService]: Заказ {order_id} отменен. Причина: {reason}")
        
        # Публикуем событие отмены заказа
        event = Event(
            event_type="order_cancelled",
            data=self.orders[order_id],
            timestamp=datetime.now(),
            source="OrderService"
        )
        self.event_bus.publish(event)
        
        return True


class NotificationService:
    """Сервис уведомлений - подписчик"""
    
    def __init__(self):
        print("[NotificationService]: Сервис уведомлений инициализирован")
    
    def handle_order_created(self, event: Event) -> None:
        """Обрабатывает событие создания заказа"""
        order = event.data
        print(f"  [NotificationService]: Отправляю email клиенту {order['customer_email']} о создании заказа {order['id']}")
        # Здесь была бы реальная логика отправки email
    
    def handle_order_confirmed(self, event: Event) -> None:
        """Обрабатывает событие подтверждения заказа"""
        order = event.data
        print(f"  [NotificationService]: Отправляю email клиенту {order['customer_email']} о подтверждении заказа {order['id']}")
        # Здесь была бы реальная логика отправки email
    
    def handle_order_cancelled(self, event: Event) -> None:
        """Обрабатывает событие отмены заказа"""
        order = event.data
        print(f"  [NotificationService]: Отправляю email клиенту {order['customer_email']} об отмене заказа {order['id']}")
        # Здесь была бы реальная логика отправки email


class InventoryService:
    """Сервис управления складом - подписчик"""
    
    def __init__(self):
        self.stock: Dict[str, int] = {
            "laptop": 10,
            "mouse": 50,
            "keyboard": 25,
            "monitor": 5
        }
        print("[InventoryService]: Сервис управления складом инициализирован")
    
    def handle_order_created(self, event: Event) -> None:
        """Обрабатывает событие создания заказа"""
        order = event.data
        print(f"  [InventoryService]: Резервирую товары для заказа {order['id']}")
        
        for item in order["items"]:
            if item in self.stock and self.stock[item] > 0:
                self.stock[item] -= 1
                print(f"    [InventoryService]: Товар '{item}' зарезервирован. Остаток: {self.stock[item]}")
            else:
                print(f"    [InventoryService]: Товар '{item}' недоступен")
    
    def handle_order_cancelled(self, event: Event) -> None:
        """Обрабатывает событие отмены заказа"""
        order = event.data
        print(f"  [InventoryService]: Возвращаю товары в склад для заказа {order['id']}")
        
        for item in order["items"]:
            if item in self.stock:
                self.stock[item] += 1
                print(f"    [InventoryService]: Товар '{item}' возвращен в склад. Остаток: {self.stock[item]}")


class PaymentService:
    """Сервис платежей - подписчик"""
    
    def __init__(self):
        print("[PaymentService]: Сервис платежей инициализирован")
    
    def handle_order_confirmed(self, event: Event) -> None:
        """Обрабатывает событие подтверждения заказа"""
        order = event.data
        print(f"  [PaymentService]: Инициирую процесс оплаты для заказа {order['id']} на сумму {order['total_amount']}")
        # Здесь была бы реальная логика обработки платежа


class AnalyticsService:
    """Сервис аналитики - подписчик"""
    
    def __init__(self):
        self.order_stats = {
            "total_orders": 0,
            "total_revenue": 0.0,
            "cancelled_orders": 0
        }
        print("[AnalyticsService]: Сервис аналитики инициализирован")
    
    def handle_order_created(self, event: Event) -> None:
        """Обрабатывает событие создания заказа"""
        order = event.data
        self.order_stats["total_orders"] += 1
        print(f"  [AnalyticsService]: Обновлена статистика заказов. Всего заказов: {self.order_stats['total_orders']}")
    
    def handle_order_confirmed(self, event: Event) -> None:
        """Обрабатывает событие подтверждения заказа"""
        order = event.data
        self.order_stats["total_revenue"] += order["total_amount"]
        print(f"  [AnalyticsService]: Обновлена статистика выручки. Общая выручка: {self.order_stats['total_revenue']}")
    
    def handle_order_cancelled(self, event: Event) -> None:
        """Обрабатывает событие отмены заказа"""
        self.order_stats["cancelled_orders"] += 1
        print(f"  [AnalyticsService]: Обновлена статистика отмен. Отмененных заказов: {self.order_stats['cancelled_orders']}")


# Демонстрация использования
def main():
    print("=== Демонстрация хорошей реализации с паттерном Publisher-Subscriber ===\n")
    
    # Создаем шину событий (можно выбрать синхронную или асинхронную)
    event_bus = SynchronousEventBus()
    # event_bus = AsynchronousEventBus()
    
    # Создаем сервисы
    order_service = OrderService(event_bus)
    notification_service = NotificationService()
    inventory_service = InventoryService()
    payment_service = PaymentService()
    analytics_service = AnalyticsService()
    
    # Подписываем сервисы на события
    event_bus.subscribe("order_created", notification_service.handle_order_created)
    event_bus.subscribe("order_created", inventory_service.handle_order_created)
    event_bus.subscribe("order_created", analytics_service.handle_order_created)
    
    event_bus.subscribe("order_confirmed", notification_service.handle_order_confirmed)
    event_bus.subscribe("order_confirmed", payment_service.handle_order_confirmed)
    event_bus.subscribe("order_confirmed", analytics_service.handle_order_confirmed)
    
    event_bus.subscribe("order_cancelled", notification_service.handle_order_cancelled)
    event_bus.subscribe("order_cancelled", inventory_service.handle_order_cancelled)
    event_bus.subscribe("order_cancelled", analytics_service.handle_order_cancelled)
    
    print("\n--- Создание заказа ---")
    order_id = order_service.create_order({
        "customer_id": 123,
        "customer_email": "customer@example.com",
        "items": ["laptop", "mouse"],
        "total_amount": 1500.0
    })
    
    print("\n--- Подтверждение заказа ---")
    order_service.confirm_order(order_id)
    
    print("\n--- Отмена заказа ---")
    order_service.cancel_order(order_id, "Клиент передумал")
    
    print("\n--- Создание второго заказа ---")
    order_id2 = order_service.create_order({
        "customer_id": 456,
        "customer_email": "customer2@example.com",
        "items": ["keyboard", "monitor"],
        "total_amount": 800.0
    })
    
    print("\n--- Подтверждение второго заказа ---")
    order_service.confirm_order(order_id2)
    
    print(f"\n--- Статистика аналитики ---")
    print(f"Всего заказов: {analytics_service.order_stats['total_orders']}")
    print(f"Общая выручка: {analytics_service.order_stats['total_revenue']}")
    print(f"Отмененных заказов: {analytics_service.order_stats['cancelled_orders']}")
    
    print(f"\n--- Состояние склада ---")
    for item, stock in inventory_service.stock.items():
        print(f"{item}: {stock} шт.")


if __name__ == "__main__":
    main()


"""
Плюсы реализации с паттерном Publisher-Subscriber:

1. Слабая связанность:
   - Издатель не знает о подписчиках
   - Подписчики не знают друг о друге
   - Легко добавлять и удалять компоненты

2. Масштабируемость:
   - Легко добавлять новых подписчиков
   - Можно реализовать асинхронную обработку
   - Поддержка множественных подписчиков

3. Гибкость:
   - Подписчики могут подписываться на разные события
   - Легко изменить логику обработки событий
   - Возможность фильтрации событий

4. Тестируемость:
   - Каждый сервис можно тестировать изолированно
   - Легко мокать события для тестирования
   - Простое тестирование интеграции

5. Расширяемость:
   - Новые сервисы легко интегрируются
   - Не нужно изменять существующий код
   - Соблюдается принцип открытости/закрытости

6. Асинхронность:
   - Поддержка асинхронной обработки событий
   - Неблокирующая публикация событий
   - Возможность обработки в фоновом режиме

7. Надежность:
   - Обработка ошибок в подписчиках
   - Изоляция сбоев между компонентами
   - Возможность повторной обработки событий

8. Мониторинг:
   - Легко отслеживать поток событий
   - Простое логирование событий
   - Возможность аудита действий

9. Производительность:
   - Эффективная обработка множественных событий
   - Возможность оптимизации подписчиков
   - Поддержка приоритизации событий

10. Архитектурная чистота:
    - Четкое разделение ответственности
    - Соблюдение принципов SOLID
    - Простота понимания архитектуры
"""
