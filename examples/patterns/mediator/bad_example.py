from typing import Dict, List


class UserService:
    """Плохая реализация - жестко связанная с другими сервисами"""
    def __init__(self):
        self.logged_in_users: List[int] = []
        # Прямые ссылки на другие сервисы - нарушение принципов
        self.post_service = None
        self.notification_service = None
        self.friend_service = None
    
    def set_services(self, post_service, notification_service, friend_service):
        """Устанавливает прямые ссылки на другие сервисы"""
        self.post_service = post_service
        self.notification_service = notification_service
        self.friend_service = friend_service
    
    def login(self, user_id: int) -> None:
        """Пользователь входит в систему"""
        self.logged_in_users.append(user_id)
        print(f"Пользователь {user_id} вошел в систему")
        
        # Прямое взаимодействие с другими сервисами
        if self.notification_service:
            self.notification_service.send_notification(
                user_id, "Добро пожаловать! Проверьте новые уведомления."
            )
    
    def logout(self, user_id: int) -> None:
        """Пользователь выходит из системы"""
        if user_id in self.logged_in_users:
            self.logged_in_users.remove(user_id)
        print(f"Пользователь {user_id} вышел из системы")
    
    def is_user_logged_in(self, user_id: int) -> bool:
        return user_id in self.logged_in_users


class PostService:
    """Плохая реализация - знает о других сервисах"""
    def __init__(self):
        self.posts: Dict[int, Dict] = {}
        # Прямые ссылки на другие сервисы
        self.user_service = None
        self.notification_service = None
        self.friend_service = None
    
    def set_services(self, user_service, notification_service, friend_service):
        """Устанавливает прямые ссылки на другие сервисы"""
        self.user_service = user_service
        self.notification_service = notification_service
        self.friend_service = friend_service
    
    def create_post(self, user_id: int, content: str) -> int:
        """Создает новый пост"""
        post_id = len(self.posts) + 1
        self.posts[post_id] = {
            "id": post_id,
            "author_id": user_id,
            "content": content
        }
        print(f"Создан пост {post_id} пользователем {user_id}")
        
        # Прямое взаимодействие с другими сервисами
        if (self.friend_service and self.notification_service and 
            user_id in self.friend_service.friendships):
            
            friends = self.friend_service.friendships[user_id]
            for friend_id in friends:
                if self.user_service.is_user_logged_in(friend_id):
                    self.notification_service.send_notification(
                        friend_id,
                        f"Ваш друг {user_id} опубликовал новый пост #{post_id}"
                    )
        
        return post_id
    
    def delete_post(self, post_id: int, user_id: int) -> None:
        """Удаляет пост"""
        if post_id in self.posts and self.posts[post_id]["author_id"] == user_id:
            del self.posts[post_id]
            print(f"Пост {post_id} удален пользователем {user_id}")


class NotificationService:
    """Плохая реализация - простая, но жестко связанная"""
    def __init__(self):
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


class FriendService:
    """Плохая реализация - знает о других сервисах"""
    def __init__(self):
        self.friendships: Dict[int, List[int]] = {}
        self.pending_requests: Dict[int, List[int]] = {}
        # Прямые ссылки на другие сервисы
        self.user_service = None
        self.notification_service = None
    
    def set_services(self, user_service, notification_service):
        """Устанавливает прямые ссылки на другие сервисы"""
        self.user_service = user_service
        self.notification_service = notification_service
    
    def send_friend_request(self, from_user: int, to_user: int) -> None:
        """Отправляет запрос в друзья"""
        if to_user not in self.pending_requests:
            self.pending_requests[to_user] = []
        self.pending_requests[to_user].append(from_user)
        
        print(f"Пользователь {from_user} отправил запрос в друзья пользователю {to_user}")
        
        # Прямое взаимодействие с другими сервисами
        if (self.user_service and self.notification_service and 
            self.user_service.is_user_logged_in(to_user)):
            
            self.notification_service.send_notification(
                to_user,
                f"Пользователь {from_user} хочет добавить вас в друзья"
            )
    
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
            
            print(f"Пользователь {user_id} принял запрос в друзья от {friend_id}")
            
            # Прямое взаимодействие с другими сервисами
            if self.notification_service:
                self.notification_service.send_notification(
                    user_id,
                    f"Вы и {friend_id} теперь друзья!"
                )
                self.notification_service.send_notification(
                    friend_id,
                    f"Вы и {user_id} теперь друзья!"
                )


class SocialMediaApp:
    """Приложение с жестко связанными сервисами"""
    def __init__(self):
        # Создаем сервисы
        self.user_service = UserService()
        self.post_service = PostService()
        self.notification_service = NotificationService()
        self.friend_service = FriendService()
        
        # Устанавливаем взаимные ссылки - создаем жесткую связанность
        self._setup_services()
    
    def _setup_services(self) -> None:
        """Настраивает взаимные ссылки между сервисами"""
        # UserService знает о других сервисах
        self.user_service.set_services(
            self.post_service,
            self.notification_service,
            self.friend_service
        )
        
        # PostService знает о других сервисах
        self.post_service.set_services(
            self.user_service,
            self.notification_service,
            self.friend_service
        )
        
        # FriendService знает о других сервисах
        self.friend_service.set_services(
            self.user_service,
            self.notification_service
        )
    
    def run_demo(self) -> None:
        """Запускает демонстрацию"""
        print("=== Демонстрация плохой реализации ===\n")
        
        # Пользователи входят в систему
        self.user_service.login(1)
        self.user_service.login(2)
        self.user_service.login(3)
        print()
        
        # Пользователь 1 создает пост
        self.post_service.create_post(1, "Привет всем!")
        print()
        
        # Пользователь 2 отправляет запрос в друзья пользователю 1
        self.friend_service.send_friend_request(2, 1)
        print()
        
        # Пользователь 1 принимает запрос
        self.friend_service.accept_friend_request(1, 2)
        print()
        
        # Пользователь 1 создает еще один пост
        self.post_service.create_post(1, "Как дела?")
        print()
        
        # Пользователь 2 выходит из системы
        self.user_service.logout(2)
        print()
        
        # Пользователь 1 создает пост
        self.post_service.create_post(1, "До свидания!")


# Демонстрация использования
def main():
    app = SocialMediaApp()
    app.run_demo()


if __name__ == "__main__":
    main()


"""
Чем плох этот код:

1. Жесткая связанность (Tight Coupling):
   - Каждый сервис знает о других сервисах напрямую
   - Изменение одного сервиса может сломать другие
   - Сложно тестировать компоненты изолированно

2. Нарушение принципа единственной ответственности:
   - Сервисы отвечают не только за свою логику, но и за взаимодействие с другими
   - UserService знает о том, как уведомлять пользователей
   - PostService знает о друзьях и уведомлениях

3. Сложность расширения:
   - Добавление нового сервиса требует изменения всех существующих
   - Невозможно легко изменить логику взаимодействия
   - Сложно добавить новые типы событий

4. Нарушение принципа открытости/закрытости:
   - Код закрыт для расширения, но открыт для модификации
   - Каждое изменение требует правки множества классов

5. Проблемы с тестированием:
   - Невозможно тестировать сервисы изолированно
   - Нужно создавать все зависимости для каждого теста
   - Сложно мокать взаимодействия

6. Дублирование логики:
   - Логика уведомлений разбросана по разным сервисам
   - Сложно поддерживать консистентность

7. Нарушение принципа инверсии зависимостей:
   - Сервисы зависят от конкретных реализаций, а не от абстракций
   - Сложно заменить реализации на другие

8. Сложность понимания:
   - Сложно понять, как сервисы взаимодействуют друг с другом
   - Логика взаимодействия разбросана по разным классам
"""
