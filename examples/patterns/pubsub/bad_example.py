from typing import Dict, List, Callable, Any
from datetime import datetime


class OrderService:
    """Плохая реализация сервиса заказов без паттерна Publisher-Subscriber"""
    
    def __init__(self):
        self.orders: Dict[str, dict] = {}
        # Прямые ссылки на все сервисы - жесткая связанность
        self.notification_service = None
        self.inventory_service = None
        self.payment_service = None
        self.analytics_service = None
        print("[OrderService]: Сервис заказов инициализирован")
    
    def set_notification_service(self, service):
        """Устанавливает сервис уведомлений"""
        self.notification_service = service
    
    def set_inventory_service(self, service):
        """Устанавливает сервис склада"""
        self.inventory_service = service
    
    def set_payment_service(self, service):
        """Устанавливает сервис платежей"""
        self.payment_service = service
    
    def set_analytics_service(self, service):
        """Устанавливает сервис аналитики"""
        self.analytics_service = service
    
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
        
        # Прямые вызовы всех сервисов - нарушение принципа единственной ответственности
        if self.notification_service:
            self.notification_service.send_order_created_email(order)
        
        if self.inventory_service:
            self.inventory_service.reserve_items(order)
        
        if self.analytics_service:
            self.analytics_service.track_order_created(order)
        
        return order_id
    
    def confirm_order(self, order_id: str) -> bool:
        """Подтверждает заказ"""
        if order_id not in self.orders:
            print(f"[OrderService]: Заказ {order_id} не найден")
            return False
        
        self.orders[order_id]["status"] = "confirmed"
        print(f"[OrderService]: Заказ {order_id} подтвержден")
        
        # Еще больше прямых вызовов
        if self.notification_service:
            self.notification_service.send_order_confirmed_email(self.orders[order_id])
        
        if self.payment_service:
            self.payment_service.process_payment(self.orders[order_id])
        
        if self.analytics_service:
            self.analytics_service.track_order_confirmed(self.orders[order_id])
        
        return True
    
    def cancel_order(self, order_id: str, reason: str) -> bool:
        """Отменяет заказ"""
        if order_id not in self.orders:
            print(f"[OrderService]: Заказ {order_id} не найден")
            return False
        
        self.orders[order_id]["status"] = "cancelled"
        self.orders[order_id]["cancellation_reason"] = reason
        print(f"[OrderService]: Заказ {order_id} отменен. Причина: {reason}")
        
        # И еще больше прямых вызовов
        if self.notification_service:
            self.notification_service.send_order_cancelled_email(self.orders[order_id])
        
        if self.inventory_service:
            self.inventory_service.return_items(self.orders[order_id])
        
        if self.analytics_service:
            self.analytics_service.track_order_cancelled(self.orders[order_id])
        
        return True


class NotificationService:
    """Сервис уведомлений"""
    
    def __init__(self):
        print("[NotificationService]: Сервис уведомлений инициализирован")
    
    def send_order_created_email(self, order: dict) -> None:
        """Отправляет email о создании заказа"""
        print(f"  [NotificationService]: Отправляю email клиенту {order['customer_email']} о создании заказа {order['id']}")
    
    def send_order_confirmed_email(self, order: dict) -> None:
        """Отправляет email о подтверждении заказа"""
        print(f"  [NotificationService]: Отправляю email клиенту {order['customer_email']} о подтверждении заказа {order['id']}")
    
    def send_order_cancelled_email(self, order: dict) -> None:
        """Отправляет email об отмене заказа"""
        print(f"  [NotificationService]: Отправляю email клиенту {order['customer_email']} об отмене заказа {order['id']}")


class InventoryService:
    """Сервис управления складом"""
    
    def __init__(self):
        self.stock: Dict[str, int] = {
            "laptop": 10,
            "mouse": 50,
            "keyboard": 25,
            "monitor": 5
        }
        print("[InventoryService]: Сервис управления складом инициализирован")
    
    def reserve_items(self, order: dict) -> None:
        """Резервирует товары для заказа"""
        print(f"  [InventoryService]: Резервирую товары для заказа {order['id']}")
        
        for item in order["items"]:
            if item in self.stock and self.stock[item] > 0:
                self.stock[item] -= 1
                print(f"    [InventoryService]: Товар '{item}' зарезервирован. Остаток: {self.stock[item]}")
            else:
                print(f"    [InventoryService]: Товар '{item}' недоступен")
    
    def return_items(self, order: dict) -> None:
        """Возвращает товары в склад"""
        print(f"  [InventoryService]: Возвращаю товары в склад для заказа {order['id']}")
        
        for item in order["items"]:
            if item in self.stock:
                self.stock[item] += 1
                print(f"    [InventoryService]: Товар '{item}' возвращен в склад. Остаток: {self.stock[item]}")


class PaymentService:
    """Сервис платежей"""
    
    def __init__(self):
        print("[PaymentService]: Сервис платежей инициализирован")
    
    def process_payment(self, order: dict) -> None:
        """Обрабатывает платеж"""
        print(f"  [PaymentService]: Инициирую процесс оплаты для заказа {order['id']} на сумму {order['total_amount']}")


class AnalyticsService:
    """Сервис аналитики"""
    
    def __init__(self):
        self.order_stats = {
            "total_orders": 0,
            "total_revenue": 0.0,
            "cancelled_orders": 0
        }
        print("[AnalyticsService]: Сервис аналитики инициализирован")
    
    def track_order_created(self, order: dict) -> None:
        """Отслеживает создание заказа"""
        self.order_stats["total_orders"] += 1
        print(f"  [AnalyticsService]: Обновлена статистика заказов. Всего заказов: {self.order_stats['total_orders']}")
    
    def track_order_confirmed(self, order: dict) -> None:
        """Отслеживает подтверждение заказа"""
        self.order_stats["total_revenue"] += order["total_amount"]
        print(f"  [AnalyticsService]: Обновлена статистика выручки. Общая выручка: {self.order_stats['total_revenue']}")
    
    def track_order_cancelled(self, order: dict) -> None:
        """Отслеживает отмену заказа"""
        self.order_stats["cancelled_orders"] += 1
        print(f"  [AnalyticsService]: Обновлена статистика отмен. Отмененных заказов: {self.order_stats['cancelled_orders']}")


# Демонстрация использования
def main():
    print("=== Демонстрация плохой реализации без паттерна Publisher-Subscriber ===\n")
    
    # Создаем все сервисы
    order_service = OrderService()
    notification_service = NotificationService()
    inventory_service = InventoryService()
    payment_service = PaymentService()
    analytics_service = AnalyticsService()
    
    # Устанавливаем зависимости - жесткая связанность
    order_service.set_notification_service(notification_service)
    order_service.set_inventory_service(inventory_service)
    order_service.set_payment_service(payment_service)
    order_service.set_analytics_service(analytics_service)
    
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
Чем плох этот код:

1. Жесткая связанность:
   - OrderService знает о всех других сервисах
   - Сложно добавлять новые сервисы
   - Нарушение принципа единственной ответственности

2. Нарушение принципа открытости/закрытости:
   - При добавлении нового сервиса нужно изменять OrderService
   - Код закрыт для расширения, но открыт для модификации

3. Сложность тестирования:
   - Нужно мокать все зависимости OrderService
   - Сложно тестировать изолированно
   - Высокая связанность между тестами

4. Нарушение принципа инверсии зависимостей:
   - OrderService зависит от конкретных реализаций сервисов
   - Сложно заменить реализации сервисов

5. Дублирование кода:
   - Одинаковая логика вызова сервисов повторяется
   - Сложно поддерживать консистентность

6. Сложность масштабирования:
   - При добавлении нового сервиса нужно изменять множество мест
   - Сложно управлять порядком выполнения операций

7. Отсутствие гибкости:
   - Нельзя легко отключить определенные сервисы
   - Сложно изменить логику обработки событий

8. Нарушение принципа единственной ответственности:
   - OrderService отвечает за заказы И за координацию других сервисов
   - Смешана бизнес-логика с логикой интеграции

9. Сложность отладки:
   - При ошибке в одном сервисе сложно понять причину
   - Нет централизованного логирования событий

10. Отсутствие асинхронности:
    - Все операции выполняются синхронно
    - Нет возможности оптимизировать производительность
"""
