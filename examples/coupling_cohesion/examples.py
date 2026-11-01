# Закон наименьшего знания
def send_email(email: str):
    pass

# Плохо
# А знает, что у заказа есть customer, у того profile, у того email
send_email(order.customer.profile.email)


# Хорошо
# Дай А ровно то, что ему нужно
send_email(order.contact_email())

# внутри Order
def contact_email(self) -> str:
    return self.customer.email


# Инверсия зависимостей. Зависим от абстракций, внедряем реализации.

from typing import Protocol


class PaymentGateway(Protocol):
    def charge(self, order_id: int, total: int) -> None: ...

class OrderService:
    def __init__(self, gateway: PaymentGateway):
        self.gateway = gateway


# Асинхронные асобытия. События и брокеры сообщений.
event_bus.publish("order.created", {"order_id": oid, "total": total})
