from abc import ABC, abstractmethod
from enum import Enum


class OrderStatus(Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    PAID = "paid"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"


class OrderState(ABC):
    def __init__(self, order: "Order"):
        self.order = order

    @abstractmethod
    def confirm(self) -> bool:
        pass

    @abstractmethod
    def pay(self, payment_reference: str) -> bool:
        pass

    @abstractmethod
    def ship(self, tracking_number: str) -> bool:
        pass

    @abstractmethod
    def deliver(self) -> bool:
        pass

    @abstractmethod
    def cancel(self) -> bool:
        pass

    @abstractmethod
    def refund(self) -> bool:
        pass

    @abstractmethod
    def get_status_info(self) -> str:
        pass


class PendingState(OrderState):
    def confirm(self) -> bool:
        self.order.set_state(ConfirmedState(self.order))
        print(f"Order {self.order.order_id} confirmed.")
        return True

    def pay(self, payment_reference: str) -> bool:
        print(f"Order {self.order.order_id} is not confirmed, can't pay")
        return False

    def ship(self, tracking_number: str) -> bool:
        print(f"Order {self.order.order_id} is not confirmed, can't ship")
        return False

    def deliver(self) -> bool:
        print(f"Order {self.order.order_id} is not confirmed, can't deliver")
        return False

    def cancel(self) -> bool:
        self.order.set_state(CancelledState(self.order))
        print(f"Order {self.order.order_id} cancelled.")
        return True

    def refund(self) -> bool:
        print(f"Order {self.order.order_id} is not payed, no need to refund")
        return False

    def get_status_info(self) -> str:
        return f"Order {self.order.order_id} is pending confirmation."


class ConfirmedState(OrderState):
    def confirm(self) -> bool:
        print(f"Order {self.order.order_id} is already confirmed.")
        return False

    def pay(self, payment_reference: str) -> bool:
        self.order.payment_reference = payment_reference
        self.order.set_state(PaidState(self.order))
        print(f"Order {self.order.order_id} paid. Reference: {payment_reference}")
        return True

    def ship(self, tracking_number: str) -> bool:
        print(f"Order {self.order.order_id} is not paid, can't ship")
        return False

    def deliver(self) -> bool:
        print(f"Order {self.order.order_id} is not paid, can't deliver")
        return False

    def cancel(self) -> bool:
        self.order.set_state(CancelledState(self.order))
        print(f"Order {self.order.order_id} cancelled.")
        return True

    def refund(self) -> bool:
        print(f"Order {self.order.order_id} is not paid, no need to refund")
        return False

    def get_status_info(self) -> str:
        return f"Order {self.order.order_id} is confirmed, pending payment."


class PaidState(OrderState):
    def confirm(self) -> bool:
        print(f"Order {self.order.order_id} is already confirmed.")
        return False

    def pay(self, payment_reference: str) -> bool:
        print(f"Order {self.order.order_id} is already paid.")
        return False

    def ship(self, tracking_number: str) -> bool:
        self.order.tracking_number = tracking_number
        self.order.set_state(ShippedState(self.order))
        print(f"Order {self.order.order_id} is shipping. Tracking number: {tracking_number}")
        return True

    def deliver(self) -> bool:
        print(f"Order {self.order.order_id} is not shipped, can't deliver")
        return False

    def cancel(self) -> bool:
        self.order.set_state(CancelledState(self.order))
        print(f"Order {self.order.order_id} is cancelled. Need to refund.")
        return True

    def refund(self) -> bool:
        self.order.set_state(RefundedState(self.order))
        print(f"Order {self.order.order_id} is returned, money redeemed.")
        return True

    def get_status_info(self) -> str:
        return f"Order {self.order.order_id} is paid, waiting for shipping."


class ShippedState(OrderState):
    def confirm(self) -> bool:
        print(f"Order {self.order.order_id} is already confirmed.")
        return False

    def pay(self, payment_reference: str) -> bool:
        print(f"Order {self.order.order_id} is already paid.")
        return False

    def ship(self, tracking_number: str) -> bool:
        print(f"Order {self.order.order_id} is already shipping.")
        return False

    def deliver(self) -> bool:
        self.order.set_state(DeliveredState(self.order))
        print(f"Order {self.order.order_id} is delivered.")
        return True

    def cancel(self) -> bool:
        print(f"Order {self.order.order_id} is already shipping, can't cancel.")
        return False

    def refund(self) -> bool:
        self.order.set_state(RefundedState(self.order))
        print(f"Order {self.order.order_id} is returned, money redeemed.")
        return True

    def get_status_info(self) -> str:
        return f"Order {self.order.order_id} is shipping. Tracking number: {self.order.tracking_number}"


class DeliveredState(OrderState):
    def confirm(self) -> bool:
        print(f"Order {self.order.order_id} is already confirmed.")
        return False

    def pay(self, payment_reference: str) -> bool:
        print(f"Order {self.order.order_id} is already paid.")
        return False

    def ship(self, tracking_number: str) -> bool:
        print(f"Order {self.order.order_id} is already shipped.")
        return False

    def deliver(self) -> bool:
        print(f"Order {self.order.order_id} is already delivered.")
        return False

    def cancel(self) -> bool:
        print(f"Order {self.order.order_id} is already delivered, can't cancel.")
        return False

    def refund(self) -> bool:
        self.order.set_state(RefundedState(self.order))
        print(f"Order {self.order.order_id} is returned, money redeemed.")
        return True

    def get_status_info(self) -> str:
        return f"Order {self.order.order_id} is delivered."


class CancelledState(OrderState):
    def confirm(self) -> bool:
        print(f"Order {self.order.order_id} is cancelled, can't confirm.")
        return False

    def pay(self, payment_reference: str) -> bool:
        print(f"Order {self.order.order_id} is cancelled, can't pay.")
        return False

    def ship(self, tracking_number: str) -> bool:
        print(f"Order {self.order.order_id} is cancelled, can't ship.")
        return False

    def deliver(self) -> bool:
        print(f"Order {self.order.order_id} is cancelled, can't deliver.")
        return False

    def cancel(self) -> bool:
        print(f"Order {self.order.order_id} is already cancelled.")
        return False

    def refund(self) -> bool:
        if self.order.payment_reference:
            self.order.set_state(RefundedState(self.order))
            print(f"Order {self.order.order_id} is returned, money redeemed.")
            return True
        else:
            print(f"Order {self.order.order_id} wasn't paid for.")
            return False

    def get_status_info(self) -> str:
        return f"Order {self.order.order_id} is cancelled."


class RefundedState(OrderState):
    def confirm(self) -> bool:
        print(f"Order {self.order.order_id} is refunded, can't confirm.")
        return False

    def pay(self, payment_reference: str) -> bool:
        print(f"Order {self.order.order_id} is refunded, can't pay.")
        return False

    def ship(self, tracking_number: str) -> bool:
        print(f"Order {self.order.order_id} is refunded, can't ship.")
        return False

    def deliver(self) -> bool:
        print(f"Order {self.order.order_id} is refunded, can't deliver.")
        return False

    def cancel(self) -> bool:
        print(f"Order {self.order.order_id} is refunded, can't cancel.")
        return False

    def refund(self) -> bool:
        print(f"Order {self.order.order_id} is already refunded.")
        return False

    def get_status_info(self) -> str:
        return f"Order {self.order.order_id} is refunded."


class Order:
    def __init__(self, order_id: int, customer_id: int, total_amount: float):
        self.order_id = order_id
        self.customer_id = customer_id
        self.total_amount = total_amount
        self.tracking_number: str | None = None
        self.payment_reference: str | None = None

        self._state = PendingState(self)

    def set_state(self, state: OrderState):
        self._state = state

    def get_state(self) -> OrderState:
        return self._state

    def confirm(self) -> bool:
        return self._state.confirm()

    def pay(self, payment_reference: str) -> bool:
        return self._state.pay(payment_reference)

    def ship(self, tracking_number: str) -> bool:
        return self._state.ship(tracking_number)

    def deliver(self) -> bool:
        return self._state.deliver()

    def cancel(self) -> bool:
        return self._state.cancel()

    def refund(self) -> bool:
        return self._state.refund()

    def get_status_info(self) -> str:
        return self._state.get_status_info()

    def set_status(self) -> OrderStatus:
        state_type = type(self._state).__name__
        status_mapping = {
            "PendingState": OrderStatus.PENDING,
            "ConfirmedState": OrderStatus.CONFIRMED,
            "PaidState": OrderStatus.PAID,
            "ShippedState": OrderStatus.SHIPPED,
            "DeliveredState": OrderStatus.DELIVERED,
            "CancellingState": OrderStatus.CANCELLED,
            "RefundedState": OrderStatus.REFUNDED,
        }
        return status_mapping.get(state_type, OrderStatus.PENDING)


def main():
    order = Order(1, 123, 1500.0)
    print(order.get_status_info())

    order.confirm()
    print(order.get_status_info())

    order2 = Order(2, 456, 2000.0)
    order2.ship("TRK123")
    print(order2.get_status_info())

    order.pay("PAY_REF_123")
    print(order.get_status_info())

    order.ship("TRK456")
    print(order.get_status_info())

    order.deliver()
    print(order.get_status_info())

    order.cancel()
    print(order.get_status_info())

    order3 = Order(3, 789, 3000.0)
    order3.confirm()
    order3.pay("PAY_REF_456")
    order3.refund()
    print(order3.get_status_info())

    order4 = Order(4, 101, 2500.0)
    order4.confirm()
    order4.pay("PAY_REF_789")
    order4.cancel()
    order4.refund()
    print(order4.get_status_info())

if __name__ == "__main__":
    main()
