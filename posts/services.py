from collections import defaultdict
from collections.abc import Callable

from users.services import UsersService


class PostsEventBus:
    def __init__(self):
        """Initialising an EventBus for posts."""
        self.subscribers: dict[str, list[Callable]] = defaultdict(list)

    def subscribe(self, event_type: str, callback: Callable):
        """Subscribe to an event type."""
        self.subscribers[event_type].append(callback)

    def publish(self, event_type: str, data=None):
        """Publish an event to all subscribers."""
        if event_type in self.subscribers:
            for callback in self.subscribers[event_type]:
                callback(data)


class CreatePostService:
    def __init__(self, event_bus: PostsEventBus):
        """Initialising a post creation service."""
        self.event_bus = event_bus

    def send_notification(self, user_id, content):
        self.event_bus.publish("post_created", (user_id, content))

bus = PostsEventBus()
create_post_service = CreatePostService(bus)
users_service = UsersService()
bus.subscribe("post_created", users_service.show_notification)
