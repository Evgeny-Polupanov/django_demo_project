"""
Пример паттерна Proxy в SQLAlchemy - ленивая загрузка отношений

SQLAlchemy использует прокси для ленивой загрузки отношений между моделями.
Когда вы обращаетесь к связанным объектам, SQLAlchemy автоматически выполняет
запрос к базе данных только при первом обращении.

Это упрощенная демонстрация того, как работает механизм ленивой загрузки.
"""

from typing import Optional, List
from dataclasses import dataclass, field


# === Имитация механизма SQLAlchemy ===

class LazyLoader:
    """Прокси для ленивой загрузки связанных объектов"""
    
    def __init__(self, loader_func, parent_id: int):
        self._loader_func = loader_func
        self._parent_id = parent_id
        self._loaded = False
        self._value: Optional[List] = None
    
    def __getattr__(self, name):
        """Перехватывает обращение к атрибутам - триггер загрузки"""
        if not self._loaded:
            print(f"[LazyLoader] Ленивая загрузка данных для parent_id={self._parent_id}")
            self._value = self._loader_func(self._parent_id)
            self._loaded = True
        return getattr(self._value, name)
    
    def __iter__(self):
        """Поддержка итерации - триггер загрузки"""
        if not self._loaded:
            print(f"[LazyLoader] Ленивая загрузка данных для parent_id={self._parent_id}")
            self._value = self._loader_func(self._parent_id)
            self._loaded = True
        return iter(self._value)
    
    def __len__(self):
        """Поддержка len() - триггер загрузки"""
        if not self._loaded:
            print(f"[LazyLoader] Ленивая загрузка данных для parent_id={self._parent_id}")
            self._value = self._loader_func(self._parent_id)
            self._loaded = True
        return len(self._value)
    
    def __repr__(self):
        if self._loaded:
            return repr(self._value)
        return f"<LazyLoader for parent_id={self._parent_id} (not loaded)>"


@dataclass
class Post:
    """Модель поста (упрощенная версия SQLAlchemy модели)"""
    id: int
    title: str
    content: str
    author_id: int
    _comments: Optional[LazyLoader] = field(default=None, init=False)
    
    def __post_init__(self):
        """Инициализация ленивого загрузчика для комментариев"""
        self._comments = LazyLoader(self._load_comments, self.id)
    
    @property
    def comments(self):
        """Свойство для доступа к комментариям (ленивая загрузка)"""
        return self._comments
    
    def _load_comments(self, post_id: int) -> List['Comment']:
        """Функция загрузки комментариев (имитация SQL запроса)"""
        # Имитация SQL запроса: SELECT * FROM comments WHERE post_id = ?
        print(f"[DB Query] SELECT * FROM comments WHERE post_id = {post_id}")
        # Имитация данных из БД
        return [
            Comment(id=1, post_id=post_id, text="Отличный пост!"),
            Comment(id=2, post_id=post_id, text="Спасибо за информацию"),
            Comment(id=3, post_id=post_id, text="Очень полезно"),
        ]


@dataclass
class Comment:
    """Модель комментария"""
    id: int
    post_id: int
    text: str


def main():
    """Демонстрация ленивой загрузки"""
    print("=== Демонстрация Proxy в SQLAlchemy (ленивая загрузка) ===\n")
    
    # Создаем пост (комментарии еще не загружены)
    post = Post(id=1, title="Паттерн Proxy", content="Описание паттерна...", author_id=10)
    print(f"Создан пост: {post.title}")
    print(f"Комментарии еще не загружены: {post._comments}\n")
    
    # Первое обращение к комментариям - происходит загрузка
    print("Первое обращение к комментариям (загрузка из БД):")
    comments = list(post.comments)
    print(f"Загружено комментариев: {len(comments)}\n")
    
    # Второе обращение - данные уже в памяти
    print("Второе обращение к комментариям (из памяти):")
    for comment in post.comments:
        print(f"  - {comment.text}")
    print()
    
    # Использование len() - тоже триггер загрузки
    print("Создаем новый пост:")
    post2 = Post(id=2, title="Новый пост", content="...", author_id=20)
    print(f"Количество комментариев (загрузка): {len(post2.comments)}")


if __name__ == "__main__":
    main()

