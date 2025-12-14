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
