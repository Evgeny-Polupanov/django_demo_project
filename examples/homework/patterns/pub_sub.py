from collections import defaultdict
from collections.abc import Callable


class EventBus:
    def __init__(self):
        """Initialize an empty subscribers' dictionary."""
        self.subscribers: dict[str, list[Callable]] = defaultdict(list)

    def subscribe(self, event_type: str, callback: Callable):
        self.subscribers[event_type].append(callback)

    def publish(self, event_type: str, data: tuple[str, str]):
        if event_type in self.subscribers:
            for callback in self.subscribers[event_type]:
                callback(data)


class PublisherService:
    def __init__(self, event_bus: EventBus):
        """Initialize a service with a publisher."""
        self.event_bus = event_bus

    def publish_issue(self, data=None):
        category, content = data
        self.event_bus.publish(category, content)


class HorrorService:
    def send_notification(self, data=None):
        print("A horror story came out:")
        print(data)


class ComedyService:
    def send_notification(self, data=None):
        print("A comedy story came out:")
        print(data)

bus = EventBus()
publisher_service = PublisherService(bus)
horror_service = HorrorService()
comedy_service = ComedyService()

bus.subscribe("publish_horror", horror_service.send_notification)
bus.subscribe("publish_comedy", comedy_service.send_notification)

publisher_service.publish_issue(("publish_horror", "Nightmare on Elm street"))
publisher_service.publish_issue(("publish_comedy", "Ace Ventura"))
