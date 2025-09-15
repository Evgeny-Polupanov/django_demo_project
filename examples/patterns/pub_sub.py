from collections import defaultdict
from typing import Callable, Dict, List


class EventBus:
    def __init__(self):
        # Словарь, где ключ - это название события (тема), а значение - список подписчиков
        self.subscribers: Dict[str, List[Callable]] = defaultdict(list)
        print("[EventBus]: Шина событий создана.")

    def subscribe(self, event_type: str, callback: Callable):
        """Подписывает функцию-обработчик на определенное событие."""
        print(f"[EventBus]: Новый подписчик на событие '{event_type}'")
        self.subscribers[event_type].append(callback)

    def publish(self, event_type: str, data=None):
        """Публикует событие, вызывая всех подписчиков."""
        print(f"[EventBus]: Публикуется событие '{event_type}' с данными: {data}")
        if event_type in self.subscribers:
            for callback in self.subscribers[event_type]:
                callback(data)


class OrderService:
    """Издатель: сервис заказов."""

    def __init__(self, event_bus: EventBus):
        self.event_bus = event_bus

    def create_order(self, order_data: dict):
        print("\n[OrderService]: Создаю новый заказ...")
        # ... логика создания заказа ...
        print("[OrderService]: Заказ создан.")

        # Публикуем событие, не зная, кто на него отреагирует
        self.event_bus.publish("order_created", order_data)


class NotificationService:
    """Подписчик: сервис уведомлений."""

    def send_confirmation_email(self, order_data: dict):
        print(
            f"  [NotificationService]: Отправляю email клиенту {order_data['customer_email']} о заказе #{order_data['id']}.")


class InventoryService:
    """Еще один подписчик: сервис склада."""

    def update_stock(self, order_data: dict):
        print(f"  [InventoryService]: Уменьшаю остатки на складе для товаров из заказа #{order_data['id']}.")


# --- Сборка и запуск приложения ---

# 1. Создаем шину событий
bus = EventBus()

# 2. Создаем экземпляры наших сервисов
order_service = OrderService(bus)
notification_service = NotificationService()
inventory_service = InventoryService()

# 3. Подписываем подписчиков на событие 'order_created'
bus.subscribe("order_created", notification_service.send_confirmation_email)
bus.subscribe("order_created", inventory_service.update_stock)

# 4. Запускаем бизнес-процесс
# OrderService просто делает свою работу. Он не знает о существовании
# NotificationService или InventoryService.
order_service.create_order({
    "id": "Z-5678",
    "customer_email": "test@example.com",
    "items": ["laptop", "mouse"]
})