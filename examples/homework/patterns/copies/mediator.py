from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum


class EventType(Enum):
    USER_LOGIN = "user_login"
    USER_LOGOUT = "user_logout"
    POST_CREATED = "post_created"
    POST_DELETED = "post_deleted"
    COMMENT_ADDED = "comment_added"
    FRIEND_REQUEST = "friend_request"
    FRIEND_ACCEPTED = "friend_accepted"


@dataclass
class Event:
    event_type: EventType
    sender_id: int
    data: dict


class Mediator(ABC):
    @abstractmethod
    def notify(self, sender: "Component", event: Event) -> None:
        pass


class Component(ABC):
    def __init__(self, mediator: Mediator, component_id: int):
        self.mediator = mediator
        self.component_id = component_id

    def send_event(self, event_type: EventType, data: dict) -> None:
        event = Event(event_type, self.component_id, data)
        self.mediator.notify(self, event)


class UserService(Component):
    def __init__(self, mediator: Mediator):
        super().__init__(mediator, 1)
        self.logged_in_users: list[int] = []

    def login(self, user_id: int) -> None:
        self.logged_in_users.append(user_id)
        self.send_event(EventType.USER_LOGIN, {"user_id": user_id})
        print(f"User {user_id} is logged in")

    def logout(self, user_id: int) -> None:
        if user_id in self.logged_in_users:
            self.logged_in_users.remove(user_id)
        self.send_event(EventType.USER_LOGOUT, {"user_id": user_id})
        print(f"User {user_id} is logged out")

    def is_user_logged_in(self, user_id: int) -> bool:
        return user_id in self.logged_in_users


class PostService(Component):
    def __init__(self, mediator: Mediator):
        super().__init__(mediator, 2)
        self.posts: dict[int, dict] = {}

    def create_post(self, user_id: int, content: str) -> int:
        post_id = len(self.posts) + 1
        self.posts[post_id] = {
            "id": post_id,
            "author_id": user_id,
            "content": content,
        }
        self.send_event(EventType.POST_CREATED, {
            "post_id": post_id,
            "author_id": user_id,
            "content": content,
        })
        print(f"Post {post_id} is created by user {user_id}")
        return post_id

    def delete_post(self, post_id: int, user_id: int) -> None:
        if post_id in self.posts and self.posts[post_id]["author_id"] == user_id:
            del self.posts[post_id]
            self.send_event(EventType.POST_DELETED, {
                "post_id": post_id,
                "user_id": user_id,
            })
            print(f"Post {post_id} is deleted by user {user_id}")


class NotificationService(Component):
    def __init__(self, mediator: Mediator):
        super().__init__(mediator, 3)
        self.notifications: list[dict] = []

    def send_notification(self, user_id: int, message: str) -> None:
        notification = {
            "user_id": user_id,
            "message": message,
            "timestamp": "now",
        }
        self.notifications.append(notification)
        print(f"Notification for user {user_id}: {message}")

    def get_user_notifications(self, user_id: int) -> list[dict]:
        return [n for n in self.notifications if n["user_id"] == user_id]


class FriendService(Component):
    def __init__(self, mediator: Mediator):
        super().__init__(mediator, 4)
        self.friendships: dict[int, list[int]] = {}
        self.pending_requests: dict[int, list[int]] = {}

    def send_friend_request(self, from_user: int, to_user: int) -> None:
        if to_user not in self.pending_requests:
            self.pending_requests[to_user] = []
        self.pending_requests[to_user].append(from_user)

    def accept_friend_request(self, user_id: int, friend_id: int) -> None:
        if (user_id in self.pending_requests and
            friend_id in self.pending_requests[user_id]):
            self.pending_requests[user_id].remove(friend_id)

            if user_id not in self.friendships:
                self.friendships[user_id] = []
            if friend_id not in self.friendships:
                self.friendships[friend_id] = []

            self.friendships[user_id].append(friend_id)
            self.friendships[friend_id].append(user_id)

            self.send_event(EventType.FRIEND_ACCEPTED, {
                "user_id": user_id,
                "friend_id": friend_id,
            })
            print(f"Friend {friend_id} is accepted by user {user_id}")


class SocialMediaMediator(Mediator):
    def __init__(self):
        self.user_service: UserService | None = None
        self.post_service: PostService | None = None
        self.notification_service: NotificationService | None = None
        self.friend_service: FriendService | None = None

    def set_components(
            self,
            user_service: UserService,
            post_service: PostService,
            notification_service: NotificationService,
            friend_service: FriendService,
    ) -> None:
        self.user_service = user_service
        self.post_service = post_service
        self.notification_service = notification_service
        self.friend_service = friend_service

    def notify(self, sender: "Component", event: Event) -> None:
        match event.event_type:
            case EventType.USER_LOGIN:
                self._handle_user_login(event)
            case EventType.USER_LOGOUT:
                self._handle_user_logout(event)
            case EventType.POST_CREATED:
                self._handle_post_created(event)
            case EventType.POST_DELETED:
                self._handle_post_deleted(event)
            case EventType.COMMENT_ADDED:
                self._handle_comment_added(event)
            case EventType.FRIEND_REQUEST:
                self._handle_friend_request(event)
            case EventType.FRIEND_ACCEPTED:
                self._handle_friend_accepted(event)
            case _:
                raise Exception(f"Unknown event type: {event.event_type}")

    def _handle_user_login(self, event: Event) -> None:
        user_id = event.data["user_id"]
        self.notification_service.send_notification(
            user_id,
            "Welcome! Check your notifications."
        )

    def _handle_user_logout(self, event: Event) -> None:
        user_id = event.data["user_id"]
        print(f"User {user_id} logged out")

    def _handle_post_created(self, event: Event) -> None:
        author_id = event.data["author_id"]
        post_id = event.data["post_id"]

        if (self.friend_service and
            author_id in self.friend_service.friendships):

            friends = self.friend_service.friendships[author_id]
            for friend_id in friends:
                if self.user_service.is_user_logged_in(friend_id):
                    self.notification_service.send_notification(
                        friend_id,
                        f"Your friend {author_id} posted a new post #{post_id}"
                    )

    def _handle_post_deleted(self, event: Event) -> None:
        user_id = event.data["user_id"]
        post_id = event.data["post_id"]
        print(f"Post #{post_id} was deleted by user {user_id}")

    def _handle_comment_added(self, event: Event) -> None:
        commenter_id = event.data["commenter_id"]
        post_author_id = event.data["post_author_id"]

        if commenter_id != post_author_id:
            self.notification_service.send_notification(
                post_author_id,
                f"User {commenter_id} commented on your post"
            )

    def _handle_friend_request(self, event: Event) -> None:
        from_user = event.data["from_user"]
        to_user = event.data["to_user"]

        if self.user_service.is_user_logged_in(to_user):
            self.notification_service.send_notification(
                to_user,
                f"User {from_user} has sent you a friend request"
            )

    def _handle_friend_accepted(self, event: Event) -> None:
        user_id = event.data["user_id"]
        friend_id = event.data["friend_id"]

        self.notification_service.send_notification(
            user_id,
            f"You and {friend_id} are friends now."
        )
        self.notification_service.send_notification(
            friend_id,
            f"You and {user_id} are friends now."
        )


def main():
    mediator = SocialMediaMediator()

    user_service = UserService(mediator)
    post_service = PostService(mediator)
    notification_service = NotificationService(mediator)
    friend_service = FriendService(mediator)

    mediator.set_components(user_service, post_service, notification_service, friend_service)

    user_service.login(1)
    user_service.login(2)
    user_service.login(3)

    post_service.create_post(1, "Hello there!")

    friend_service.send_friend_request(2, 1)
    friend_service.accept_friend_request(1, 2)

    post_service.create_post(1, "How are you?")

    user_service.logout(2)

    post_service.create_post(1, "Bye!")

if __name__ == "__main__":
    main()
