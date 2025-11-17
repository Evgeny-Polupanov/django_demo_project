"""
Пример паттерна Proxy в unittest.mock - Mock объекты

unittest.mock использует паттерн Proxy для создания Mock объектов,
которые перехватывают вызовы методов и позволяют настраивать их поведение
для тестирования.

Это демонстрация того, как работает механизм Mock объектов.
"""

from typing import Any, Callable, Optional, Dict
from functools import wraps


# === Упрощенная имитация unittest.mock.Mock ===

class MockProxy:
    """Прокси для перехвата вызовов методов (упрощенная версия unittest.mock.Mock)"""
    
    def __init__(self, spec: Optional[Any] = None):
        self._spec = spec
        self._return_value: Optional[Any] = None
        self._side_effect: Optional[Callable] = None
        self._call_count = 0
        self._call_args_list: list = []
        self._configured_methods: Dict[str, Any] = {}
    
    def configure_mock(self, **kwargs):
        """Настройка поведения Mock (как в unittest.mock)"""
        for key, value in kwargs.items():
            if key.startswith('return_value'):
                self._return_value = value
            elif key.startswith('side_effect'):
                self._side_effect = value
            else:
                # Настройка методов
                if hasattr(self, key):
                    setattr(self, key, value)
                else:
                    self._configured_methods[key] = value
    
    def __getattr__(self, name: str):
        """Перехватывает обращение к несуществующим атрибутам/методам"""
        if name in self._configured_methods:
            return self._configured_methods[name]
        
        # Создаем новый Mock для вложенных атрибутов
        mock_attr = MockProxy()
        setattr(self, name, mock_attr)
        return mock_attr
    
    def __call__(self, *args, **kwargs):
        """Перехватывает вызов Mock как функции"""
        self._call_count += 1
        self._call_args_list.append((args, kwargs))
        
        print(f"[MockProxy] Вызов с args={args}, kwargs={kwargs}")
        
        if self._side_effect:
            if callable(self._side_effect):
                return self._side_effect(*args, **kwargs)
            elif isinstance(self._side_effect, Exception):
                raise self._side_effect
            else:
                return self._side_effect
        
        return self._return_value
    
    @property
    def call_count(self) -> int:
        """Количество вызовов"""
        return self._call_count
    
    @property
    def call_args_list(self) -> list:
        """Список аргументов всех вызовов"""
        return self._call_args_list.copy()
    
    def assert_called(self):
        """Проверка, что Mock был вызван"""
        if self._call_count == 0:
            raise AssertionError("Mock не был вызван")
    
    def assert_called_once(self):
        """Проверка, что Mock был вызван один раз"""
        if self._call_count != 1:
            raise AssertionError(f"Mock был вызван {self._call_count} раз(а), ожидался 1 вызов")
    
    def assert_called_with(self, *args, **kwargs):
        """Проверка аргументов последнего вызова"""
        if not self._call_args_list:
            raise AssertionError("Mock не был вызван")
        last_call = self._call_args_list[-1]
        if last_call != (args, kwargs):
            raise AssertionError(f"Ожидался вызов с {args}, {kwargs}, получен {last_call}")


# === Пример использования ===

class DatabaseService:
    """Сервис для работы с БД (реальный объект)"""
    
    def save_user(self, username: str, email: str) -> dict:
        """Сохраняет пользователя в БД"""
        print(f"[DatabaseService] Сохранение пользователя: {username}, {email}")
        return {"id": 1, "username": username, "email": email}
    
    def get_user(self, user_id: int) -> dict:
        """Получает пользователя из БД"""
        print(f"[DatabaseService] Получение пользователя с id={user_id}")
        return {"id": user_id, "username": "test", "email": "test@example.com"}


class UserService:
    """Сервис пользователей (зависит от DatabaseService)"""
    
    def __init__(self, db_service: DatabaseService):
        self.db_service = db_service
    
    def create_user(self, username: str, email: str) -> dict:
        """Создает пользователя"""
        return self.db_service.save_user(username, email)


def test_user_service_with_mock():
    """Тест с использованием Mock (прокси для DatabaseService)"""
    print("=== Демонстрация Proxy в unittest.mock ===\n")
    
    # Создаем Mock вместо реального DatabaseService
    print("1. Создание Mock объекта:")
    mock_db = MockProxy()
    mock_db.save_user.return_value = {"id": 1, "username": "alice", "email": "alice@test.com"}
    print(f"   Mock создан: {mock_db}\n")
    
    # Используем Mock в тестируемом сервисе
    print("2. Использование Mock в сервисе:")
    user_service = UserService(mock_db)
    result = user_service.create_user("alice", "alice@test.com")
    print(f"   Результат: {result}\n")
    
    # Проверяем, что метод был вызван
    print("3. Проверка вызовов:")
    mock_db.save_user.assert_called()
    mock_db.save_user.assert_called_with("alice", "alice@test.com")
    print(f"   Количество вызовов: {mock_db.save_user.call_count}")
    print(f"   Аргументы вызовов: {mock_db.save_user.call_args_list}\n")
    
    # Использование side_effect
    print("4. Использование side_effect:")
    mock_db2 = MockProxy()
    mock_db2.get_user.side_effect = lambda user_id: {"id": user_id, "username": f"user_{user_id}"}
    
    result1 = mock_db2.get_user(1)
    result2 = mock_db2.get_user(2)
    print(f"   Результат 1: {result1}")
    print(f"   Результат 2: {result2}")
    print(f"   Количество вызовов: {mock_db2.get_user.call_count}")


def main():
    """Демонстрация использования Mock"""
    test_user_service_with_mock()


if __name__ == "__main__":
    main()

