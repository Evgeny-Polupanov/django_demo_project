from typing import Optional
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


class Order:
    """Плохая реализация заказа без паттерна State"""
    
    def __init__(self, order_id: int, customer_id: int, total_amount: float):
        self.order_id = order_id
        self.customer_id = customer_id
        self.total_amount = total_amount
        self.status = OrderStatus.PENDING
        self.tracking_number: Optional[str] = None
        self.payment_reference: Optional[str] = None
    
    def confirm(self) -> bool:
        """Подтверждает заказ"""
        # Множественные условные операторы для каждого статуса
        if self.status == OrderStatus.PENDING:
            self.status = OrderStatus.CONFIRMED
            print(f"Заказ {self.order_id} подтвержден")
            return True
        elif self.status == OrderStatus.CONFIRMED:
            print(f"Заказ {self.order_id} уже подтвержден")
            return False
        elif self.status == OrderStatus.PAID:
            print(f"Заказ {self.order_id} уже оплачен")
            return False
        elif self.status == OrderStatus.SHIPPED:
            print(f"Заказ {self.order_id} уже отправлен")
            return False
        elif self.status == OrderStatus.DELIVERED:
            print(f"Заказ {self.order_id} уже доставлен")
            return False
        elif self.status == OrderStatus.CANCELLED:
            print(f"Заказ {self.order_id} отменен, нельзя подтвердить")
            return False
        elif self.status == OrderStatus.REFUNDED:
            print(f"Заказ {self.order_id} возвращен, нельзя подтвердить")
            return False
        else:
            print(f"Неизвестный статус заказа {self.order_id}")
            return False
    
    def pay(self, payment_reference: str) -> bool:
        """Оплачивает заказ"""
        # Дублирование логики проверки статусов
        if self.status == OrderStatus.PENDING:
            print(f"Заказ {self.order_id} не подтвержден, нельзя оплатить")
            return False
        elif self.status == OrderStatus.CONFIRMED:
            self.status = OrderStatus.PAID
            self.payment_reference = payment_reference
            print(f"Заказ {self.order_id} оплачен, референс: {payment_reference}")
            return True
        elif self.status == OrderStatus.PAID:
            print(f"Заказ {self.order_id} уже оплачен")
            return False
        elif self.status == OrderStatus.SHIPPED:
            print(f"Заказ {self.order_id} уже отправлен")
            return False
        elif self.status == OrderStatus.DELIVERED:
            print(f"Заказ {self.order_id} уже доставлен")
            return False
        elif self.status == OrderStatus.CANCELLED:
            print(f"Заказ {self.order_id} отменен, нельзя оплатить")
            return False
        elif self.status == OrderStatus.REFUNDED:
            print(f"Заказ {self.order_id} возвращен, нельзя оплатить")
            return False
        else:
            print(f"Неизвестный статус заказа {self.order_id}")
            return False
    
    def ship(self, tracking_number: str) -> bool:
        """Отправляет заказ"""
        # Еще больше дублирования логики
        if self.status == OrderStatus.PENDING:
            print(f"Заказ {self.order_id} не подтвержден, нельзя отправить")
            return False
        elif self.status == OrderStatus.CONFIRMED:
            print(f"Заказ {self.order_id} не оплачен, нельзя отправить")
            return False
        elif self.status == OrderStatus.PAID:
            self.status = OrderStatus.SHIPPED
            self.tracking_number = tracking_number
            print(f"Заказ {self.order_id} отправлен, трек-номер: {tracking_number}")
            return True
        elif self.status == OrderStatus.SHIPPED:
            print(f"Заказ {self.order_id} уже отправлен")
            return False
        elif self.status == OrderStatus.DELIVERED:
            print(f"Заказ {self.order_id} уже доставлен")
            return False
        elif self.status == OrderStatus.CANCELLED:
            print(f"Заказ {self.order_id} отменен, нельзя отправить")
            return False
        elif self.status == OrderStatus.REFUNDED:
            print(f"Заказ {self.order_id} возвращен, нельзя отправить")
            return False
        else:
            print(f"Неизвестный статус заказа {self.order_id}")
            return False
    
    def deliver(self) -> bool:
        """Доставляет заказ"""
        # Продолжение дублирования
        if self.status == OrderStatus.PENDING:
            print(f"Заказ {self.order_id} не подтвержден, нельзя доставить")
            return False
        elif self.status == OrderStatus.CONFIRMED:
            print(f"Заказ {self.order_id} не оплачен, нельзя доставить")
            return False
        elif self.status == OrderStatus.PAID:
            print(f"Заказ {self.order_id} не отправлен, нельзя доставить")
            return False
        elif self.status == OrderStatus.SHIPPED:
            self.status = OrderStatus.DELIVERED
            print(f"Заказ {self.order_id} доставлен")
            return True
        elif self.status == OrderStatus.DELIVERED:
            print(f"Заказ {self.order_id} уже доставлен")
            return False
        elif self.status == OrderStatus.CANCELLED:
            print(f"Заказ {self.order_id} отменен, нельзя доставить")
            return False
        elif self.status == OrderStatus.REFUNDED:
            print(f"Заказ {self.order_id} возвращен, нельзя доставить")
            return False
        else:
            print(f"Неизвестный статус заказа {self.order_id}")
            return False
    
    def cancel(self) -> bool:
        """Отменяет заказ"""
        # Еще больше дублирования
        if self.status == OrderStatus.PENDING:
            self.status = OrderStatus.CANCELLED
            print(f"Заказ {self.order_id} отменен")
            return True
        elif self.status == OrderStatus.CONFIRMED:
            self.status = OrderStatus.CANCELLED
            print(f"Заказ {self.order_id} отменен")
            return True
        elif self.status == OrderStatus.PAID:
            # Сложная логика отмены оплаченного заказа
            self.status = OrderStatus.CANCELLED
            print(f"Заказ {self.order_id} отменен, требуется возврат средств")
            return True
        elif self.status == OrderStatus.SHIPPED:
            print(f"Заказ {self.order_id} уже отправлен, нельзя отменить")
            return False
        elif self.status == OrderStatus.DELIVERED:
            print(f"Заказ {self.order_id} уже доставлен, нельзя отменить")
            return False
        elif self.status == OrderStatus.CANCELLED:
            print(f"Заказ {self.order_id} уже отменен")
            return False
        elif self.status == OrderStatus.REFUNDED:
            print(f"Заказ {self.order_id} уже возвращен")
            return False
        else:
            print(f"Неизвестный статус заказа {self.order_id}")
            return False
    
    def refund(self) -> bool:
        """Возвращает средства за заказ"""
        # Максимальное дублирование логики
        if self.status == OrderStatus.PENDING:
            print(f"Заказ {self.order_id} не оплачен, возврат не требуется")
            return False
        elif self.status == OrderStatus.CONFIRMED:
            print(f"Заказ {self.order_id} не оплачен, возврат не требуется")
            return False
        elif self.status == OrderStatus.PAID:
            self.status = OrderStatus.REFUNDED
            print(f"Заказ {self.order_id} возвращен, средства возвращены")
            return True
        elif self.status == OrderStatus.SHIPPED:
            self.status = OrderStatus.REFUNDED
            print(f"Заказ {self.order_id} возвращен, средства возвращены")
            return True
        elif self.status == OrderStatus.DELIVERED:
            self.status = OrderStatus.REFUNDED
            print(f"Заказ {self.order_id} возвращен, средства возвращены")
            return True
        elif self.status == OrderStatus.CANCELLED:
            # Сложная логика возврата для отмененного заказа
            if self.payment_reference:
                self.status = OrderStatus.REFUNDED
                print(f"Заказ {self.order_id} возвращен, средства возвращены")
                return True
            else:
                print(f"Заказ {self.order_id} не был оплачен")
                return False
        elif self.status == OrderStatus.REFUNDED:
            print(f"Заказ {self.order_id} уже возвращен")
            return False
        else:
            print(f"Неизвестный статус заказа {self.order_id}")
            return False
    
    def get_status_info(self) -> str:
        """Возвращает информацию о статусе заказа"""
        # Дублирование логики отображения
        if self.status == OrderStatus.PENDING:
            return f"Заказ {self.order_id} ожидает подтверждения"
        elif self.status == OrderStatus.CONFIRMED:
            return f"Заказ {self.order_id} подтвержден, ожидает оплаты"
        elif self.status == OrderStatus.PAID:
            return f"Заказ {self.order_id} оплачен, ожидает отправки"
        elif self.status == OrderStatus.SHIPPED:
            return f"Заказ {self.order_id} отправлен, трек-номер: {self.tracking_number}"
        elif self.status == OrderStatus.DELIVERED:
            return f"Заказ {self.order_id} доставлен"
        elif self.status == OrderStatus.CANCELLED:
            return f"Заказ {self.order_id} отменен"
        elif self.status == OrderStatus.REFUNDED:
            return f"Заказ {self.order_id} возвращен"
        else:
            return f"Заказ {self.order_id} имеет неизвестный статус"


# Демонстрация использования
def main():
    print("=== Демонстрация плохой реализации заказа ===\n")
    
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
    print(f"Статус: {order3.get_status_info()}")


if __name__ == "__main__":
    main()


"""
Чем плох этот код:

1. Множественные условные операторы:
   - Каждый метод содержит длинную цепочку if-elif
   - Логика разбросана по всем методам
   - Сложно понять, какие переходы возможны

2. Дублирование кода:
   - Одинаковая логика проверки статусов повторяется в каждом методе
   - Сложно поддерживать консистентность
   - При изменении логики нужно править множество мест

3. Нарушение принципа единственной ответственности:
   - Класс Order знает о всех возможных состояниях
   - Смешана бизнес-логика с логикой управления состоянием
   - Сложно тестировать отдельные состояния

4. Сложность расширения:
   - Добавление нового состояния требует изменения всех методов
   - Сложно добавить новые переходы между состояниями
   - Высокий риск внесения ошибок при изменениях

5. Нарушение принципа открытости/закрытости:
   - Код закрыт для расширения, но открыт для модификации
   - Каждое изменение требует правки существующего кода

6. Сложность тестирования:
   - Нужно тестировать все комбинации состояний и действий
   - Сложно изолировать тестирование отдельных переходов
   - Высокая связанность между тестами

7. Плохая читаемость:
   - Методы становятся очень длинными
   - Сложно понять логику переходов между состояниями
   - Высокий cognitive load при чтении кода

8. Отсутствие инкапсуляции:
   - Логика состояний не инкапсулирована
   - Сложно переиспользовать логику состояний
   - Нарушение принципа инкапсуляции
"""

