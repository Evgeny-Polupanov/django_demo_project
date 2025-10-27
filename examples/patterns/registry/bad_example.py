from typing import Dict, Any, Optional, List
from datetime import datetime


class DatabaseService:
    """Сервис базы данных"""
    
    def __init__(self):
        self.connected = False
        print("[DatabaseService]: Сервис базы данных инициализирован")
    
    def connect(self) -> bool:
        self.connected = True
        print("[DatabaseService]: Подключение к базе данных установлено")
        return True
    
    def execute_query(self, query: str) -> List[Dict[str, Any]]:
        if not self.connected:
            raise RuntimeError("База данных не подключена")
        
        print(f"[DatabaseService]: Выполняется запрос: {query}")
        # Симуляция выполнения запроса
        return [{"id": 1, "name": "Test User", "email": "test@example.com"}]


class EmailService:
    """Сервис email"""
    
    def __init__(self):
        print("[EmailService]: Сервис email инициализирован")
    
    def send_email(self, to: str, subject: str, body: str) -> bool:
        print(f"[EmailService]: Отправка email на {to}: {subject}")
        return True


class CacheService:
    """Сервис кэширования"""
    
    def __init__(self):
        self._cache: Dict[str, Any] = {}
        print("[CacheService]: Сервис кэширования инициализирован")
    
    def get(self, key: str) -> Optional[Any]:
        print(f"[CacheService]: Получение значения по ключу: {key}")
        return self._cache.get(key)
    
    def set(self, key: str, value: Any, ttl: int = 3600) -> bool:
        print(f"[CacheService]: Установка значения по ключу: {key}")
        self._cache[key] = value
        return True


class UserService:
    """Плохая реализация сервиса пользователей без паттерна Registry"""
    
    def __init__(self):
        # Прямые зависимости - жесткая связанность
        self.db_service = DatabaseService()
        self.email_service = EmailService()
        self.cache_service = CacheService()
        print("[UserService]: Сервис пользователей инициализирован")
    
    def get_user(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Получает пользователя по ID"""
        try:
            # Проверяем кэш
            cache_key = f"user:{user_id}"
            cached_user = self.cache_service.get(cache_key)
            if cached_user:
                print(f"[UserService]: Пользователь {user_id} найден в кэше")
                return cached_user
            
            # Получаем из базы данных
            query = f"SELECT * FROM users WHERE id = {user_id}"
            result = self.db_service.execute_query(query)
            
            if result:
                user = result[0]
                # Сохраняем в кэш
                self.cache_service.set(cache_key, user)
                print(f"[UserService]: Пользователь {user_id} получен из базы данных")
                return user
            
            return None
            
        except Exception as e:
            print(f"[UserService]: Ошибка при получении пользователя {user_id}: {e}")
            return None
    
    def send_notification(self, user_id: int, message: str) -> bool:
        """Отправляет уведомление пользователю"""
        try:
            # Получаем пользователя
            user = self.get_user(user_id)
            if not user:
                return False
            
            # Отправляем email
            success = self.email_service.send_email(
                to=user["email"],
                subject="Уведомление",
                body=message
            )
            
            print(f"[UserService]: Уведомление отправлено пользователю {user_id}")
            return success
            
        except Exception as e:
            print(f"[UserService]: Ошибка при отправке уведомления: {e}")
            return False


class OrderService:
    """Плохая реализация сервиса заказов без паттерна Registry"""
    
    def __init__(self):
        # Прямые зависимости - жесткая связанность
        self.db_service = DatabaseService()
        self.cache_service = CacheService()
        print("[OrderService]: Сервис заказов инициализирован")
    
    def create_order(self, user_id: int, items: List[str]) -> Optional[str]:
        """Создает заказ"""
        try:
            # Создаем заказ
            order_id = f"ORD-{datetime.now().strftime('%Y%m%d%H%M%S')}"
            order_data = {
                "id": order_id,
                "user_id": user_id,
                "items": items,
                "created_at": datetime.now().isoformat()
            }
            
            # Сохраняем в базу данных (симуляция)
            query = f"INSERT INTO orders (id, user_id, items) VALUES ('{order_id}', {user_id}, '{','.join(items)}')"
            self.db_service.execute_query(query)
            
            # Сохраняем в кэш
            cache_key = f"order:{order_id}"
            self.cache_service.set(cache_key, order_data)
            
            print(f"[OrderService]: Заказ {order_id} создан")
            return order_id
            
        except Exception as e:
            print(f"[OrderService]: Ошибка при создании заказа: {e}")
            return None


class NotificationService:
    """Плохая реализация сервиса уведомлений без паттерна Registry"""
    
    def __init__(self):
        # Прямые зависимости - жесткая связанность
        self.email_service = EmailService()
        self.user_service = UserService()  # Создает свои собственные зависимости!
        print("[NotificationService]: Сервис уведомлений инициализирован")
    
    def send_order_notification(self, user_id: int, order_id: str) -> bool:
        """Отправляет уведомление о заказе"""
        try:
            # Получаем пользователя через user_service
            user = self.user_service.get_user(user_id)
            if not user:
                return False
            
            # Отправляем email
            success = self.email_service.send_email(
                to=user["email"],
                subject="Заказ создан",
                body=f"Ваш заказ {order_id} успешно создан"
            )
            
            print(f"[NotificationService]: Уведомление о заказе {order_id} отправлено пользователю {user_id}")
            return success
            
        except Exception as e:
            print(f"[NotificationService]: Ошибка при отправке уведомления: {e}")
            return False


class Application:
    """Главный класс приложения"""
    
    def __init__(self):
        # Создаем все сервисы - множественные экземпляры одних и тех же сервисов
        self.user_service = UserService()
        self.order_service = OrderService()
        self.notification_service = NotificationService()
        
        # Подключаемся к базе данных для каждого сервиса отдельно
        self.user_service.db_service.connect()
        self.order_service.db_service.connect()
        
        print("[Application]: Приложение инициализировано")
    
    def process_order(self, user_id: int, items: List[str]) -> bool:
        """Обрабатывает заказ"""
        try:
            # Создаем заказ
            order_id = self.order_service.create_order(user_id, items)
            if not order_id:
                return False
            
            # Отправляем уведомление
            success = self.notification_service.send_order_notification(user_id, order_id)
            
            print(f"[Application]: Заказ {order_id} обработан")
            return success
            
        except Exception as e:
            print(f"[Application]: Ошибка при обработке заказа: {e}")
            return False


# Демонстрация использования
def main():
    print("=== Демонстрация плохой реализации без паттерна Registry ===\n")
    
    # Создаем приложение
    app = Application()
    
    print("\n--- Обработка заказа ---")
    
    # Обрабатываем заказ
    success = app.process_order(1, ["laptop", "mouse"])
    if success:
        print("Заказ успешно обработан")
    else:
        print("Ошибка при обработке заказа")
    
    print("\n--- Проблемы текущей реализации ---")
    print("1. Множественные экземпляры сервисов:")
    print(f"   - DatabaseService создан {3} раз(а)")
    print(f"   - EmailService создан {3} раз(а)")
    print(f"   - CacheService создан {3} раз(а)")
    
    print("\n2. Жесткая связанность:")
    print("   - UserService знает о конкретных реализациях")
    print("   - OrderService знает о конкретных реализациях")
    print("   - NotificationService создает свои зависимости")
    
    print("\n3. Сложность тестирования:")
    print("   - Нужно мокать все зависимости в каждом сервисе")
    print("   - Сложно изолировать тестирование")
    print("   - Высокая связанность между тестами")
    
    print("\n4. Сложность замены реализаций:")
    print("   - Нужно изменять код во всех сервисах")
    print("   - Сложно переключаться между реализациями")
    print("   - Нарушение принципа открытости/закрытости")
    
    print("\n--- Демонстрация проблемы с множественными экземплярами ---")
    
    # Создаем еще один UserService
    another_user_service = UserService()
    
    # Устанавливаем значение в кэш через первый сервис
    app.user_service.cache_service.set("test_key", "value_from_first_service")
    
    # Пытаемся получить значение через второй сервис
    value = another_user_service.cache_service.get("test_key")
    print(f"Значение из второго сервиса: {value}")  # None, потому что это разные экземпляры!
    
    print("\n--- Демонстрация проблемы с заменой реализаций ---")
    
    # Если мы хотим заменить EmailService на другую реализацию,
    # нам нужно изменить код во всех сервисах, которые его используют
    print("Для замены EmailService нужно изменить код в:")
    print("- UserService.__init__()")
    print("- NotificationService.__init__()")
    print("- И во всех других сервисах, которые его используют")


if __name__ == "__main__":
    main()


"""
Чем плох этот код:

1. Жесткая связанность:
   - Каждый сервис знает о конкретных реализациях
   - Сложно заменять реализации
   - Нарушение принципа инверсии зависимостей

2. Множественные экземпляры:
   - Одинаковые сервисы создаются многократно
   - Неэффективное использование памяти
   - Отсутствие единого состояния

3. Сложность тестирования:
   - Нужно мокать все зависимости в каждом сервисе
   - Сложно создавать тестовые конфигурации
   - Высокая связанность между тестами

4. Нарушение принципа единственной ответственности:
   - Сервисы отвечают за создание своих зависимостей
   - Смешана бизнес-логика с логикой управления зависимостями

5. Сложность управления жизненным циклом:
   - Нет централизованного управления сервисами
   - Сложно контролировать создание и уничтожение объектов
   - Отсутствие контроля над ресурсами

6. Отсутствие конфигурируемости:
   - Нельзя легко менять реализации через конфигурацию
   - Сложно адаптировать под разные окружения
   - Отсутствие гибкости в настройке

7. Проблемы с производительностью:
   - Множественное создание одинаковых объектов
   - Отсутствие кэширования экземпляров
   - Неэффективное использование ресурсов

8. Сложность отладки:
   - Сложно отследить, где создаются сервисы
   - Отсутствие централизованного логирования
   - Проблемы с диагностикой

9. Нарушение принципа открытости/закрытости:
   - Код закрыт для расширения, но открыт для модификации
   - Каждое изменение требует правки множества мест

10. Отсутствие масштабируемости:
    - Сложно добавлять новые сервисы
    - Проблемы с управлением сложностью
    - Отсутствие архитектурной гибкости
"""
