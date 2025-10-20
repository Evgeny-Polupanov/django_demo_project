from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Dict, List, Optional
from dataclasses import dataclass
from enum import Enum


class EventType(Enum):
    """Типы событий в системе"""
    USER_LOGIN = "user_login"
    USER_LOGOUT = "user_logout"
    POST_CREATED = "post_created"
    POST_DELETED = "post_deleted"
    COMMENT_ADDED = "comment_added"
    FRIEND_REQUEST = "friend_request"
    FRIEND_ACCEPTED = "friend_accepted"


@dataclass
class Event:
    """Событие в системе"""
    event_type: EventType
    sender_id: int
    data: Dict


class Mediator(ABC):
    """Абстрактный посредник"""
    @abstractmethod
    def notify(self, sender: 'Component', event: Event) -> None:
        """Уведомляет посредника о событии от компонента"""
        pass


class Component(ABC):
    """Абстрактный компонент"""
    def __init__(self, mediator: Mediator, component_id: int):
        self.mediator = mediator
        self.component_id = component_id
    
    def send_event(self, event_type: EventType, data: Dict) -> None:
        """Отправляет событие через посредника"""
        event = Event(event_type, self.component_id, data)
        self.mediator.notify(self, event)


class UserService(Component):
    """Сервис пользователей"""
    def __init__(self, mediator: Mediator):
        super().__init__(mediator, 1)
        self.logged_in_users: List[int] = []
    
    def login(self, user_id: int) -> None:
        """Пользователь входит в систему"""
        self.logged_in_users.append(user_id)
        self.send_event(EventType.USER_LOGIN, {"user_id": user_id})
        print(f"Пользователь {user_id} вошел в систему")
    
    def logout(self, user_id: int) -> None:
        """Пользователь выходит из системы"""
        if user_id in self.logged_in_users:
            self.logged_in_users.remove(user_id)
        self.send_event(EventType.USER_LOGOUT, {"user_id": user_id})
        print(f"Пользователь {user_id} вышел из системы")
    
    def is_user_logged_in(self, user_id: int) -> bool:
        """Проверяет, вошел ли пользователь в систему"""
        return user_id in self.logged_in_users


class PostService(Component):
    """Сервис постов"""
    def __init__(self, mediator: Mediator):
        super().__init__(mediator, 2)
        self.posts: Dict[int, Dict] = {}
    
    def create_post(self, user_id: int, content: str) -> int:
        """Создает новый пост"""
        post_id = len(self.posts) + 1
        self.posts[post_id] = {
            "id": post_id,
            "author_id": user_id,
            "content": content
        }
        self.send_event(EventType.POST_CREATED, {
            "post_id": post_id,
            "author_id": user_id,
            "content": content
        })
        print(f"Создан пост {post_id} пользователем {user_id}")
        return post_id
    
    def delete_post(self, post_id: int, user_id: int) -> None:
        """Удаляет пост"""
        if post_id in self.posts and self.posts[post_id]["author_id"] == user_id:
            del self.posts[post_id]
            self.send_event(EventType.POST_DELETED, {
                "post_id": post_id,
                "user_id": user_id
            })
            print(f"Пост {post_id} удален пользователем {user_id}")


class NotificationService(Component):
    """Сервис уведомлений"""
    def __init__(self, mediator: Mediator):
        super().__init__(mediator, 3)
        self.notifications: List[Dict] = []
    
    def send_notification(self, user_id: int, message: str) -> None:
        """Отправляет уведомление пользователю"""
        notification = {
            "user_id": user_id,
            "message": message,
            "timestamp": "now"
        }
        self.notifications.append(notification)
        print(f"Уведомление для пользователя {user_id}: {message}")
    
    def get_user_notifications(self, user_id: int) -> List[Dict]:
        """Получает уведомления пользователя"""
        return [n for n in self.notifications if n["user_id"] == user_id]


class FriendService(Component):
    """Сервис друзей"""
    def __init__(self, mediator: Mediator):
        super().__init__(mediator, 4)
        self.friendships: Dict[int, List[int]] = {}
        self.pending_requests: Dict[int, List[int]] = {}
    
    def send_friend_request(self, from_user: int, to_user: int) -> None:
        """Отправляет запрос в друзья"""
        if to_user not in self.pending_requests:
            self.pending_requests[to_user] = []
        self.pending_requests[to_user].append(from_user)
        
        self.send_event(EventType.FRIEND_REQUEST, {
            "from_user": from_user,
            "to_user": to_user
        })
        print(f"Пользователь {from_user} отправил запрос в друзья пользователю {to_user}")
    
    def accept_friend_request(self, user_id: int, friend_id: int) -> None:
        """Принимает запрос в друзья"""
        if (user_id in self.pending_requests and 
            friend_id in self.pending_requests[user_id]):
            
            self.pending_requests[user_id].remove(friend_id)
            
            # Добавляем дружбу в обе стороны
            if user_id not in self.friendships:
                self.friendships[user_id] = []
            if friend_id not in self.friendships:
                self.friendships[friend_id] = []
            
            self.friendships[user_id].append(friend_id)
            self.friendships[friend_id].append(user_id)
            
            self.send_event(EventType.FRIEND_ACCEPTED, {
                "user_id": user_id,
                "friend_id": friend_id
            })
            print(f"Пользователь {user_id} принял запрос в друзья от {friend_id}")


class SocialMediaMediator(Mediator):
    """Конкретный посредник для социальной сети"""
    def __init__(self):
        self.user_service: Optional[UserService] = None
        self.post_service: Optional[PostService] = None
        self.notification_service: Optional[NotificationService] = None
        self.friend_service: Optional[FriendService] = None
    
    def set_components(self, 
                      user_service: UserService,
                      post_service: PostService,
                      notification_service: NotificationService,
                      friend_service: FriendService) -> None:
        """Устанавливает компоненты"""
        self.user_service = user_service
        self.post_service = post_service
        self.notification_service = notification_service
        self.friend_service = friend_service
    
    def notify(self, sender: Component, event: Event) -> None:
        """Обрабатывает события от компонентов"""
        if event.event_type == EventType.USER_LOGIN:
            self._handle_user_login(event)
        elif event.event_type == EventType.USER_LOGOUT:
            self._handle_user_logout(event)
        elif event.event_type == EventType.POST_CREATED:
            self._handle_post_created(event)
        elif event.event_type == EventType.POST_DELETED:
            self._handle_post_deleted(event)
        elif event.event_type == EventType.COMMENT_ADDED:
            self._handle_comment_added(event)
        elif event.event_type == EventType.FRIEND_REQUEST:
            self._handle_friend_request(event)
        elif event.event_type == EventType.FRIEND_ACCEPTED:
            self._handle_friend_accepted(event)
    
    def _handle_user_login(self, event: Event) -> None:
        """Обрабатывает вход пользователя"""
        user_id = event.data["user_id"]
        self.notification_service.send_notification(
            user_id, 
            "Добро пожаловать! Проверьте новые уведомления."
        )
    
    def _handle_user_logout(self, event: Event) -> None:
        """Обрабатывает выход пользователя"""
        user_id = event.data["user_id"]
        print(f"Пользователь {user_id} завершил сессию")
    
    def _handle_post_created(self, event: Event) -> None:
        """Обрабатывает создание поста"""
        author_id = event.data["author_id"]
        post_id = event.data["post_id"]
        
        # Уведомляем друзей о новом посте
        if (self.friend_service and 
            author_id in self.friend_service.friendships):
            
            friends = self.friend_service.friendships[author_id]
            for friend_id in friends:
                if self.user_service.is_user_logged_in(friend_id):
                    self.notification_service.send_notification(
                        friend_id,
                        f"Ваш друг {author_id} опубликовал новый пост #{post_id}"
                    )
    
    def _handle_post_deleted(self, event: Event) -> None:
        """Обрабатывает удаление поста"""
        user_id = event.data["user_id"]
        post_id = event.data["post_id"]
        print(f"Пост {post_id} был удален пользователем {user_id}")
    
    def _handle_comment_added(self, event: Event) -> None:
        """Обрабатывает добавление комментария"""
        commenter_id = event.data["commenter_id"]
        post_author_id = event.data["post_author_id"]
        
        if commenter_id != post_author_id:
            self.notification_service.send_notification(
                post_author_id,
                f"Пользователь {commenter_id} прокомментировал ваш пост"
            )
    
    def _handle_friend_request(self, event: Event) -> None:
        """Обрабатывает запрос в друзья"""
        to_user = event.data["to_user"]
        from_user = event.data["from_user"]
        
        if self.user_service.is_user_logged_in(to_user):
            self.notification_service.send_notification(
                to_user,
                f"Пользователь {from_user} хочет добавить вас в друзья"
            )
    
    def _handle_friend_accepted(self, event: Event) -> None:
        """Обрабатывает принятие запроса в друзья"""
        user_id = event.data["user_id"]
        friend_id = event.data["friend_id"]
        
        # Уведомляем обоих пользователей
        self.notification_service.send_notification(
            user_id,
            f"Вы и {friend_id} теперь друзья!"
        )
        self.notification_service.send_notification(
            friend_id,
            f"Вы и {user_id} теперь друзья!"
        )


# Демонстрация использования
def main():
    # Создаем посредника
    mediator = SocialMediaMediator()
    
    # Создаем компоненты
    user_service = UserService(mediator)
    post_service = PostService(mediator)
    notification_service = NotificationService(mediator)
    friend_service = FriendService(mediator)
    
    # Устанавливаем компоненты в посредника
    mediator.set_components(user_service, post_service, notification_service, friend_service)
    
    print("=== Демонстрация работы социальной сети ===\n")
    
    # Пользователи входят в систему
    user_service.login(1)
    user_service.login(2)
    user_service.login(3)
    print()
    
    # Пользователь 1 создает пост
    post_service.create_post(1, "Привет всем!")
    print()
    
    # Пользователь 2 отправляет запрос в друзья пользователю 1
    friend_service.send_friend_request(2, 1)
    print()
    
    # Пользователь 1 принимает запрос
    friend_service.accept_friend_request(1, 2)
    print()
    
    # Пользователь 1 создает еще один пост (друзья получат уведомление)
    post_service.create_post(1, "Как дела?")
    print()
    
    # Пользователь 2 выходит из системы
    user_service.logout(2)
    print()
    
    # Пользователь 1 создает пост (друзья не получат уведомление, так как 2 не онлайн)
    post_service.create_post(1, "До свидания!")


if __name__ == "__main__":
    main()


"""
Плюсы реализации:
- Компоненты не знают друг о друге напрямую
- Легко добавлять новые компоненты без изменения существующих
- Централизованная логика взаимодействия в посреднике
- Компоненты можно переиспользовать в других контекстах
- Четкое разделение ответственности

SOLID принципы:
- Single Responsibility: каждый компонент отвечает за свою область
- Open/Closed: легко добавлять новые компоненты и события
- Dependency Inversion: компоненты зависят от абстракции Mediator
- Interface Segregation: компоненты используют только нужные методы посредника
"""


