import queue
import threading
from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime


@dataclass
class Event:
    event_type: str
    data: any
    timestamp: datetime
    source: str


class EventBus(ABC):
    @abstractmethod
    def subscribe(self, event_type: str, callback: Callable[[Event], None]) -> None:
        pass

    @abstractmethod
    def unsubscribe(self, event_type: str, callback: Callable[[Event], None]) -> None:
        pass

    @abstractmethod
    def publish(self, event: Event) -> None:
        pass


class SynchronousEventBus(EventBus):
    def __init__(self):
        self._subscribers: dict[str, list[Callable[[Event], None]]] = {}
        self._lock = threading.RLock()
        print("A synchronous event bus is created")

    def subscribe(self, event_type: str, callback: Callable[[Event], None]) -> None:
        with self._lock:
            if event_type not in self._subscribers:
                self._subscribers[event_type] = []
            self._subscribers[event_type].append(callback)
            print(f"A subscriber to event {event_type} was created")

    def unsubscribe(self, event_type: str, callback: Callable[[Event], None]) -> None:
        with self._lock:
            if event_type in self._subscribers:
                try:
                    self._subscribers[event_type].remove(callback)
                    print(f"A subscriber to event {event_type} was removed")
                except ValueError:
                    print(f"A subscriber to event {event_type} was not found")

    def publish(self, event: Event) -> None:
        with self._lock:
            event_type = event.event_type
            if event_type in self._subscribers:
                print(f"A subscriber to event {event_type} is being published from {event.source}")
                for callback in self._subscribers[event_type]:
                    try:
                        callback(event)
                    except Exception as e:
                        print(f"An exception occurred while publishing event {event_type}: {e}")


class AsynchronousEventBus(EventBus):
    def __init__(self):
        self._subscribers: dict[str, list[Callable[[Event], None]]] = {}
        self._event_queue: queue.Queue = queue.Queue()
        self._lock = threading.RLock()
        self._worker_thread = threading.Thread(target=self._process_events, daemon=True)
        self._running = True
        self._worker_thread.start()
        print("An asynchronous event bus is created")

    def subscribe(self, event_type: str, callback: Callable[[Event], None]) -> None:
        with self._lock:
            if event_type not in self._subscribers:
                self._subscribers[event_type] = []
            self._subscribers[event_type].append(callback)
            print(f"A subscriber to event {event_type} was created")

    def unsubscribe(self, event_type: str, callback: Callable[[Event], None]) -> None:
        with self._lock:
            if event_type in self._subscribers:
                try:
                    self._subscribers[event_type].remove(callback)
                    print(f"A subscriber to event {event_type} was removed")
                except ValueError:
                    print(f"A subscriber to event {event_type} was not found")

    def publish(self, event: Event) -> None:
        self._event_queue.put(event)
        print(f"An event {event.event_type} was added to the queue")

    def _process_events(self) -> None:
        while self._running:
            try:
                event = self._event_queue.get(timeout=1)
                with self._lock:
                    event_type = event.event_type
                    print(f"Event {event_type} of {event.source} is being processed")
                    for callback in self._subscribers[event_type]:
                        try:
                            callback(event)
                        except Exception as e:
                            print(f"An exception occurred while processing event {event_type}: {e}")
                self._event_queue.task_done()
            except queue.Empty:
                continue

    def stop(self) -> None:
        self._running = False
        self._worker_thread.join()


class OrderService:
    def __init__(self, event_bus: EventBus):
        self._event_bus = event_bus
        self.orders: dict[str, dict] = {}
        print("An order service initialized")

    def create_order(self, order_data: dict) -> str:
        order_id = f"ORD-{len(self.orders) + 1}"
        order = {
            "id": order_id,
            "customer_id": order_data["customer_id"],
            "customer_email": order_data["customer_email"],
            "items": order_data["items"],
            "total_amount": order_data["total_amount"],
            "status": "created",
            "created_at": datetime.now(),
        }
        self.orders[order_id] = order
        print(f"An order with id {order_id} was created")

        event = Event(
            event_type="order_created",
            data=order,
            timestamp=datetime.now(),
            source="OrderService",
        )
        self._event_bus.publish(event)

        return order_id

    def confirm_order(self, order_id: str) -> bool:
        if order_id not in self.orders:
            print(f"An order with id {order_id} was not found")
            return False

        self.orders[order_id]["status"] = "confirmed"
        print(f"An order with id {order_id} was confirmed")

        event = Event(
            event_type="order_confirmed",
            data=self.orders[order_id],
            timestamp=datetime.now(),
            source="OrderService",
        )
        self._event_bus.publish(event)

        return True

    def cancel_order(self, order_id: str, reason: str) -> bool:
        if order_id not in self.orders:
            print(f"An order with id {order_id} was not found")
            return False

        self.orders[order_id]["status"] = "cancelled"
        self.orders[order_id]["cancellation_reason"] = reason
        print(f"An order with id {order_id} was canceled. The reason is '{reason}'")

        event = Event(
            event_type="order_cancelled",
            data=self.orders[order_id],
            timestamp=datetime.now(),
            source="OrderService",
        )
        self._event_bus.publish(event)

        return True


class NotificationService:
    def __init__(self):
        print("A notification service initialized")

    def handle_order_created(self, event: Event) -> None:
        order = event.data
        print(f"An order with id {order['id']} was sent to {order["customer_email"]}")

    def handle_order_confirmed(self, event: Event) -> None:
        order = event.data
        print(f"An order with id {order['id']} was confirmed for user {order["customer_email"]}.")

    def handle_order_canceled(self, event: Event) -> None:
        order = event.data
        print(f"Sent a message to {order['customer_email']} that order {order['id']} was cancelled.")


def main():
    event_bus = SynchronousEventBus()

    order_service = OrderService(event_bus)
    notification_service = NotificationService()

    event_bus.subscribe("order_created", notification_service.handle_order_created)
    event_bus.subscribe("order_confirmed", notification_service.handle_order_confirmed)
    event_bus.subscribe("order_canceled", notification_service.handle_order_canceled)

    order_id = order_service.create_order({
        "customer_id": 123,
        "customer_email": "jack@test.com",
        "items": ["laptop", "mouse"],
        "total_amount": 1500,
    })

    order_service.confirm_order(order_id)
    order_service.cancel_order(order_id, "The client changed their mind")

if __name__ == "__main__":
    main()
