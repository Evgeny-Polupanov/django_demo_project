from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Optional, Dict, Any
from enum import Enum


class OrderStatus(Enum):
    """Статусы заказа"""
    PENDING = "pending"
    CONFIRMED = "confirmed"
    PAID = "paid"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"


class OrderState(ABC):
    """Абстрактное состояние заказа"""
    
    def __init__(self, order: 'Order'):
        self.order = order
    
    @abstractmethod
    def confirm(self) -> bool:
        """Подтверждает заказ"""
        pass
    
    @abstractmethod
    def pay(self, payment_reference: str) -> bool:
        """Оплачивает заказ"""
        pass
    
    @abstractmethod
    def ship(self, tracking_number: str) -> bool:
        """Отправляет заказ"""
        pass
    
    @abstractmethod
    def deliver(self) -> bool:
        """Доставляет заказ"""
        pass
    
    @abstractmethod
    def cancel(self) -> bool:
        """Отменяет заказ"""
        pass
    
    @abstractmethod
    def refund(self) -> bool:
        """Возвращает средства за заказ"""
        pass
    
    @abstractmethod
    def get_status_info(self) -> str:
        """Возвращает информацию о статусе заказа"""
        pass


class PendingState(OrderState):
    """Состояние ожидания подтверждения"""
    
    def confirm(self) -> bool:
        """Подтверждает заказ"""
        self.order.set_state(ConfirmedState(self.order))
        print(f"Заказ {self.order.order_id} подтвержден")
        return True
    
    def pay(self, payment_reference: str) -> bool:
        """Нельзя оплатить неподтвержденный заказ"""
        print(f"Заказ {self.order.order_id} не подтвержден, нельзя оплатить")
        return False
    
    def ship(self, tracking_number: str) -> bool:
        """Нельзя отправить неподтвержденный заказ"""
        print(f"Заказ {self.order.order_id} не подтвержден, нельзя отправить")
        return False
    
    def deliver(self) -> bool:
        """Нельзя доставить неподтвержденный заказ"""
        print(f"Заказ {self.order.order_id} не подтвержден, нельзя доставить")
        return False
    
    def cancel(self) -> bool:
        """Отменяет заказ"""
        self.order.set_state(CancelledState(self.order))
        print(f"Заказ {self.order.order_id} отменен")
        return True
    
    def refund(self) -> bool:
        """Нельзя вернуть неподтвержденный заказ"""
        print(f"Заказ {self.order.order_id} не оплачен, возврат не требуется")
        return False
    
    def get_status_info(self) -> str:
        return f"Заказ {self.order.order_id} ожидает подтверждения"


class ConfirmedState(OrderState):
    """Состояние подтвержденного заказа"""
    
    def confirm(self) -> bool:
        """Заказ уже подтвержден"""
        print(f"Заказ {self.order.order_id} уже подтвержден")
        return False
    
    def pay(self, payment_reference: str) -> bool:
        """Оплачивает заказ"""
        self.order.payment_reference = payment_reference
        self.order.set_state(PaidState(self.order))
        print(f"Заказ {self.order.order_id} оплачен, референс: {payment_reference}")
        return True
    
    def ship(self, tracking_number: str) -> bool:
        """Нельзя отправить неоплаченный заказ"""
        print(f"Заказ {self.order.order_id} не оплачен, нельзя отправить")
        return False
    
    def deliver(self) -> bool:
        """Нельзя доставить неоплаченный заказ"""
        print(f"Заказ {self.order.order_id} не оплачен, нельзя доставить")
        return False
    
    def cancel(self) -> bool:
        """Отменяет заказ"""
        self.order.set_state(CancelledState(self.order))
        print(f"Заказ {self.order.order_id} отменен")
        return True
    
    def refund(self) -> bool:
        """Нельзя вернуть неоплаченный заказ"""
        print(f"Заказ {self.order.order_id} не оплачен, возврат не требуется")
        return False
    
    def get_status_info(self) -> str:
        return f"Заказ {self.order.order_id} подтвержден, ожидает оплаты"


class PaidState(OrderState):
    """Состояние оплаченного заказа"""
    
    def confirm(self) -> bool:
        """Заказ уже подтвержден"""
        print(f"Заказ {self.order.order_id} уже подтвержден")
        return False
    
    def pay(self, payment_reference: str) -> bool:
        """Заказ уже оплачен"""
        print(f"Заказ {self.order.order_id} уже оплачен")
        return False
    
    def ship(self, tracking_number: str) -> bool:
        """Отправляет заказ"""
        self.order.tracking_number = tracking_number
        self.order.set_state(ShippedState(self.order))
        print(f"Заказ {self.order.order_id} отправлен, трек-номер: {tracking_number}")
        return True
    
    def deliver(self) -> bool:
        """Нельзя доставить неотправленный заказ"""
        print(f"Заказ {self.order.order_id} не отправлен, нельзя доставить")
        return False
    
    def cancel(self) -> bool:
        """Отменяет заказ (требует возврата средств)"""
        self.order.set_state(CancelledState(self.order))
        print(f"Заказ {self.order.order_id} отменен, требуется возврат средств")
        return True
    
    def refund(self) -> bool:
        """Возвращает средства"""
        self.order.set_state(RefundedState(self.order))
        print(f"Заказ {self.order.order_id} возвращен, средства возвращены")
        return True
    
    def get_status_info(self) -> str:
        return f"Заказ {self.order.order_id} оплачен, ожидает отправки"


class ShippedState(OrderState):
    """Состояние отправленного заказа"""
    
    def confirm(self) -> bool:
        """Заказ уже подтвержден"""
        print(f"Заказ {self.order.order_id} уже подтвержден")
        return False
    
    def pay(self, payment_reference: str) -> bool:
        """Заказ уже оплачен"""
        print(f"Заказ {self.order.order_id} уже оплачен")
        return False
    
    def ship(self, tracking_number: str) -> bool:
        """Заказ уже отправлен"""
        print(f"Заказ {self.order.order_id} уже отправлен")
        return False
    
    def deliver(self) -> bool:
        """Доставляет заказ"""
        self.order.set_state(DeliveredState(self.order))
        print(f"Заказ {self.order.order_id} доставлен")
        return True
    
    def cancel(self) -> bool:
        """Нельзя отменить отправленный заказ"""
        print(f"Заказ {self.order.order_id} уже отправлен, нельзя отменить")
        return False
    
    def refund(self) -> bool:
        """Возвращает средства за отправленный заказ"""
        self.order.set_state(RefundedState(self.order))
        print(f"Заказ {self.order.order_id} возвращен, средства возвращены")
        return True
    
    def get_status_info(self) -> str:
        return f"Заказ {self.order.order_id} отправлен, трек-номер: {self.order.tracking_number}"


class DeliveredState(OrderState):
    """Состояние доставленного заказа"""
    
    def confirm(self) -> bool:
        """Заказ уже подтвержден"""
        print(f"Заказ {self.order.order_id} уже подтвержден")
        return False
    
    def pay(self, payment_reference: str) -> bool:
        """Заказ уже оплачен"""
        print(f"Заказ {self.order.order_id} уже оплачен")
        return False
    
    def ship(self, tracking_number: str) -> bool:
        """Заказ уже отправлен"""
        print(f"Заказ {self.order.order_id} уже отправлен")
        return False
    
    def deliver(self) -> bool:
        """Заказ уже доставлен"""
        print(f"Заказ {self.order.order_id} уже доставлен")
        return False
    
    def cancel(self) -> bool:
        """Нельзя отменить доставленный заказ"""
        print(f"Заказ {self.order.order_id} уже доставлен, нельзя отменить")
        return False
    
    def refund(self) -> bool:
        """Возвращает средства за доставленный заказ"""
        self.order.set_state(RefundedState(self.order))
        print(f"Заказ {self.order.order_id} возвращен, средства возвращены")
        return True
    
    def get_status_info(self) -> str:
        return f"Заказ {self.order.order_id} доставлен"


class CancelledState(OrderState):
    """Состояние отмененного заказа"""
    
    def confirm(self) -> bool:
        """Нельзя подтвердить отмененный заказ"""
        print(f"Заказ {self.order.order_id} отменен, нельзя подтвердить")
        return False
    
    def pay(self, payment_reference: str) -> bool:
        """Нельзя оплатить отмененный заказ"""
        print(f"Заказ {self.order.order_id} отменен, нельзя оплатить")
        return False
    
    def ship(self, tracking_number: str) -> bool:
        """Нельзя отправить отмененный заказ"""
        print(f"Заказ {self.order.order_id} отменен, нельзя отправить")
        return False
    
    def deliver(self) -> bool:
        """Нельзя доставить отмененный заказ"""
        print(f"Заказ {self.order.order_id} отменен, нельзя доставить")
        return False
    
    def cancel(self) -> bool:
        """Заказ уже отменен"""
        print(f"Заказ {self.order.order_id} уже отменен")
        return False
    
    def refund(self) -> bool:
        """Возвращает средства за отмененный заказ (если был оплачен)"""
        if self.order.payment_reference:
            self.order.set_state(RefundedState(self.order))
            print(f"Заказ {self.order.order_id} возвращен, средства возвращены")
            return True
        else:
            print(f"Заказ {self.order.order_id} не был оплачен")
            return False
    
    def get_status_info(self) -> str:
        return f"Заказ {self.order.order_id} отменен"


class RefundedState(OrderState):
    """Состояние возвращенного заказа"""
    
    def confirm(self) -> bool:
        """Нельзя подтвердить возвращенный заказ"""
        print(f"Заказ {self.order.order_id} возвращен, нельзя подтвердить")
        return False
    
    def pay(self, payment_reference: str) -> bool:
        """Нельзя оплатить возвращенный заказ"""
        print(f"Заказ {self.order.order_id} возвращен, нельзя оплатить")
        return False
    
    def ship(self, tracking_number: str) -> bool:
        """Нельзя отправить возвращенный заказ"""
        print(f"Заказ {self.order.order_id} возвращен, нельзя отправить")
        return False
    
    def deliver(self) -> bool:
        """Нельзя доставить возвращенный заказ"""
        print(f"Заказ {self.order.order_id} возвращен, нельзя доставить")
        return False
    
    def cancel(self) -> bool:
        """Нельзя отменить возвращенный заказ"""
        print(f"Заказ {self.order.order_id} возвращен, нельзя отменить")
        return False
    
    def refund(self) -> bool:
        """Заказ уже возвращен"""
        print(f"Заказ {self.order.order_id} уже возвращен")
        return False
    
    def get_status_info(self) -> str:
        return f"Заказ {self.order.order_id} возвращен"


class Order:
    """Заказ с использованием паттерна State"""
    
    def __init__(self, order_id: int, customer_id: int, total_amount: float):
        self.order_id = order_id
        self.customer_id = customer_id
        self.total_amount = total_amount
        self.tracking_number: Optional[str] = None
        self.payment_reference: Optional[str] = None
        
        # Устанавливаем начальное состояние
        self._state = PendingState(self)
    
    def set_state(self, state: OrderState) -> None:
        """Устанавливает новое состояние заказа"""
        self._state = state
    
    def get_state(self) -> OrderState:
        """Возвращает текущее состояние заказа"""
        return self._state
    
    def confirm(self) -> bool:
        """Подтверждает заказ"""
        return self._state.confirm()
    
    def pay(self, payment_reference: str) -> bool:
        """Оплачивает заказ"""
        return self._state.pay(payment_reference)
    
    def ship(self, tracking_number: str) -> bool:
        """Отправляет заказ"""
        return self._state.ship(tracking_number)
    
    def deliver(self) -> bool:
        """Доставляет заказ"""
        return self._state.deliver()
    
    def cancel(self) -> bool:
        """Отменяет заказ"""
        return self._state.cancel()
    
    def refund(self) -> bool:
        """Возвращает средства за заказ"""
        return self._state.refund()
    
    def get_status_info(self) -> str:
        """Возвращает информацию о статусе заказа"""
        return self._state.get_status_info()
    
    def get_status(self) -> OrderStatus:
        """Возвращает текущий статус заказа"""
        state_type = type(self._state).__name__
        status_mapping = {
            'PendingState': OrderStatus.PENDING,
            'ConfirmedState': OrderStatus.CONFIRMED,
            'PaidState': OrderStatus.PAID,
            'ShippedState': OrderStatus.SHIPPED,
            'DeliveredState': OrderStatus.DELIVERED,
            'CancelledState': OrderStatus.CANCELLED,
            'RefundedState': OrderStatus.REFUNDED
        }
        return status_mapping.get(state_type, OrderStatus.PENDING)


# Демонстрация использования
def main():
    print("=== Демонстрация хорошей реализации заказа с паттерном State ===\n")
    
    # Создаем заказ
    order = Order(1, 123, 1500.0)
    print(f"Создан заказ: {order.get_status_info()}\n")
    
    # Подтверждаем заказ
    order.confirm()
    print(f"Статус: {order.get_status_info()}\n")
    
    # Пытаемся отправить неподтвержденный заказ
    order2 = Order(2, 456, 2000.0)
    order2.ship("TRK123")
    print()
    
    # Оплачиваем заказ
    order.pay("PAY_REF_123")
    print(f"Статус: {order.get_status_info()}\n")
    
    # Отправляем заказ
    order.ship("TRK456")
    print(f"Статус: {order.get_status_info()}\n")
    
    # Доставляем заказ
    order.deliver()
    print(f"Статус: {order.get_status_info()}\n")
    
    # Пытаемся отменить доставленный заказ
    order.cancel()
    print()
    
    # Создаем заказ для демонстрации возврата
    order3 = Order(3, 789, 3000.0)
    order3.confirm()
    order3.pay("PAY_REF_456")
    order3.refund()
    print(f"Статус: {order3.get_status_info()}\n")
    
    # Демонстрация отмены оплаченного заказа
    order4 = Order(4, 101, 2500.0)
    order4.confirm()
    order4.pay("PAY_REF_789")
    order4.cancel()
    order4.refund()
    print(f"Статус: {order4.get_status_info()}")


if __name__ == "__main__":
    main()


"""
Плюсы реализации с паттерном State:

1. Устранение множественных условных операторов:
   - Каждое состояние инкапсулирует свою логику
   - Нет длинных цепочек if-elif
   - Логика переходов четко определена

2. Инкапсуляция логики состояний:
   - Каждый класс состояния отвечает только за свою логику
   - Легко понять, что происходит в каждом состоянии
   - Соблюдается принцип единственной ответственности

3. Легкость расширения:
   - Добавление нового состояния требует создания только одного класса
   - Не нужно изменять существующий код
   - Соблюдается принцип открытости/закрытости

4. Переиспользование состояний:
   - Состояния можно переиспользовать в других контекстах
   - Легко создавать новые типы заказов с теми же состояниями
   - Соблюдается принцип DRY

5. Упрощение тестирования:
   - Каждое состояние можно тестировать изолированно
   - Легко мокать состояния для тестирования
   - Низкая связанность между тестами

6. Читаемость кода:
   - Логика каждого состояния четко отделена
   - Легко понять, какие переходы возможны
   - Низкий cognitive load при чтении кода

7. Соблюдение SOLID принципов:
   - Single Responsibility: каждый класс состояния отвечает за одну логику
   - Open/Closed: легко добавлять новые состояния без изменения существующих
   - Liskov Substitution: все состояния взаимозаменяемы
   - Interface Segregation: интерфейс состояния содержит только нужные методы
   - Dependency Inversion: заказ зависит от абстракции состояния

8. Управление сложностью:
   - Сложная логика разбита на простые, понятные части
   - Легко отследить, в каком состоянии находится объект
   - Простое добавление новых переходов между состояниями

9. Безопасность переходов:
   - Невозможны недопустимые переходы между состояниями
   - Каждое состояние контролирует свои возможные действия
   - Предотвращение ошибок на уровне архитектуры

10. Гибкость:
    - Легко изменить логику конкретного состояния
    - Можно добавить новые действия для состояний
    - Простое изменение правил переходов между состояниями
"""

