"""
Пример паттерна Proxy в Django ORM - ленивая загрузка QuerySet

Django QuerySet использует паттерн Proxy для ленивой загрузки данных.
Запросы к базе данных выполняются только когда данные действительно нужны
(например, при итерации, вызове list(), или обращении к конкретному элементу).

Это упрощенная демонстрация того, как работает QuerySet.
"""

from typing import List, Optional, Iterator, Any
from dataclasses import dataclass



class QuerySet:
    """Прокси для ленивой загрузки данных из БД (упрощенная версия Django QuerySet)"""
    
    def __init__(self, model_class, filters: Optional[dict] = None):
        self._model_class = model_class
        self._filters = filters or {}
        self._sql_query: Optional[str] = None
        self._executed = False
        self._results: Optional[List] = None
        self._build_query()
    
    def _build_query(self):
        """Строит SQL запрос (но не выполняет его)"""
        table_name = self._model_class.__name__.lower()
        where_clause = ""
        if self._filters:
            conditions = [f"{k} = '{v}'" for k, v in self._filters.items()]
            where_clause = " WHERE " + " AND ".join(conditions)
        self._sql_query = f"SELECT * FROM {table_name}{where_clause}"
        print(f"[QuerySet] Построен запрос (но не выполнен): {self._sql_query}")
    
    def _execute(self):
        """Выполняет запрос к БД (только при необходимости)"""
        if self._executed:
            return
        
        print(f"[QuerySet] Выполнение запроса: {self._sql_query}")
        # Имитация выполнения SQL запроса
        self._results = self._model_class._fetch_from_db(self._filters)
        self._executed = True
        print(f"[QuerySet] Загружено записей: {len(self._results)}")
    
    def filter(self, **kwargs):
        """Цепочка фильтров (не выполняет запрос)"""
        new_filters = {**self._filters, **kwargs}
        return QuerySet(self._model_class, new_filters)
    
    def __iter__(self) -> Iterator:
        """Итерация - триггер выполнения запроса"""
        self._execute()
        return iter(self._results)
    
    def __getitem__(self, key):
        """Обращение по индексу - триггер выполнения запроса"""
        self._execute()
        return self._results[key]
    
    def __len__(self) -> int:
        """len() - триггер выполнения запроса"""
        self._execute()
        return len(self._results)
    
    def __bool__(self) -> bool:
        """bool() - триггер выполнения запроса"""
        self._execute()
        return len(self._results) > 0
    
    def list(self) -> List:
        """Явное преобразование в список - триггер выполнения запроса"""
        self._execute()
        return list(self._results)
    
    def first(self):
        """Получить первый элемент - триггер выполнения запроса"""
        self._execute()
        return self._results[0] if self._results else None
    
    def count(self) -> int:
        """Подсчет количества - может использовать отдельный COUNT запрос"""
        self._execute()
        return len(self._results)
    
    def __repr__(self):
        if self._executed:
            return f"<QuerySet [{len(self._results)} results]>"
        return f"<QuerySet (not executed): {self._sql_query}>"


@dataclass
class User:
    """Модель пользователя (упрощенная версия Django модели)"""
    id: int
    username: str
    email: str
    is_active: bool = True
    
    @classmethod
    def objects(cls):
        """Менеджер объектов (как в Django)"""
        return QuerySet(cls)
    
    @classmethod
    def _fetch_from_db(cls, filters: dict) -> List['User']:
        """Имитация получения данных из БД"""
        # Имитация данных из БД
        all_users = [
            User(id=1, username="alice", email="alice@example.com", is_active=True),
            User(id=2, username="bob", email="bob@example.com", is_active=True),
            User(id=3, username="charlie", email="charlie@example.com", is_active=False),
        ]
        
        # Применяем фильтры
        result = all_users
        if 'is_active' in filters:
            result = [u for u in result if u.is_active == filters['is_active']]
        if 'username' in filters:
            result = [u for u in result if u.username == filters['username']]
        
        return result


def main():
    """Демонстрация ленивой загрузки QuerySet"""
    print("=== Демонстрация Proxy в Django ORM (QuerySet) ===\n")
    
    # Создаем QuerySet (запрос еще не выполнен)
    print("1. Создание QuerySet (запрос не выполнен):")
    queryset = User.objects()
    print(f"   {queryset}\n")
    
    # Применяем фильтры (запрос все еще не выполнен)
    print("2. Применение фильтров (запрос все еще не выполнен):")
    active_users = queryset.filter(is_active=True)
    print(f"   {active_users}\n")
    
    # Итерация - триггер выполнения запроса
    print("3. Итерация по QuerySet (запрос выполняется):")
    for user in active_users:
        print(f"   - {user.username} ({user.email})")
    print()
    
    # Повторная итерация - данные уже в памяти
    print("4. Повторная итерация (данные из памяти):")
    for user in active_users:
        print(f"   - {user.username}")
    print()
    
    # Использование методов - триггеры выполнения
    print("5. Использование методов (запрос выполняется):")
    new_queryset = User.objects().filter(is_active=True)
    print(f"   Количество: {new_queryset.count()}")
    print(f"   Первый: {new_queryset.first()}")
    print(f"   Список: {new_queryset.list()}")


if __name__ == "__main__":
    main()

