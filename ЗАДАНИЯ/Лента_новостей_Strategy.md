# Техническое задание: Лента новостей с паттерном Strategy

## 1. Описание задачи

Реализовать ленту новостей с разными алгоритмами сортировки, используя паттерн Strategy. Пользователь может выбрать тип ленты через параметр `feed_type` в запросе.

## 2. Структура файлов

```
posts/
├── models.py              # Существующие модели (не изменять)
├── handlers.py            # Добавить GetPostsHandler
├── services.py            # Добавить NewsFeedService (логика видимости + стратегии)
├── feed_strategies.py     # Создать новый файл со стратегиями
│   ├── FeedSortingStrategy (абстрактный класс)
│   ├── OnlyFriendsStrategy
│   ├── MostPopularStrategy
│   └── FeedStrategyFactory
├── views.py               # Модифицировать PostListCreateView (get_queryset)
└── urls.py                # Существующие URL (не изменять)
```

## 3. Детальные требования

### 3.0. Шаг 0: Рефакторинг (Подготовка)
Прежде чем внедрять паттерн Strategy, необходимо централизовать логику фильтрации постов по видимости. Сейчас эта логика находится внутри `PostsFilterBackend`, что мешает её повторному использованию в других частях системы.

**Задача:** Перенести логику фильтрации в сервис `NewsFeedService` (файл `services.py`).

1. Создайте метод `get_visible_posts(user)` в классе `NewsFeedService`.
2. Метод должен возвращать QuerySet постов, учитывающий: статус `CHECKED`, авторство, публичность и дружбу (логика из `PostsFilterBackend`).
3. **Важно:** Логика видимости теперь будет вызываться только через хендлер (см. раздел 3.3.3). `PostsFilterBackend` больше не должен фильтровать по видимости — эта ответственность переходит к `GetPostsHandler`.

### 3.1. API Endpoint

**Endpoint:** `GET /posts/` (существующий)

**Query параметры:**
- `feed_type` (опциональный) — тип ленты:
  - `only_friends` — только посты от друзей
  - `most_popular` — по популярности (количество реакций)
  - Если не указан — используется `most_popular`.
  - Если указан неверно — возвращается ошибка 400.

**Примеры запросов:**
```
GET /posts/?feed_type=only_friends
GET /posts/?feed_type=most_popular
GET /posts/  # По умолчанию most_popular
```

### 3.2. Поток данных

```
1. Пользователь → GET /posts/?feed_type=only_friends
2. View (PostListCreateView) → вызывает get_queryset()
3. View → получает feed_type из self.request.query_params
4. View → вызывает GetPostsHandler.handle(user, feed_type)
5. Handler → вызывает NewsFeedService.get_visible_posts(user) для получения базы
6. Handler → получает стратегию через FeedStrategyFactory
7. Handler → через NewsFeedService применяет стратегию к базе
8. Handler → возвращает результат (QuerySet) в View
9. View → DRF автоматически применяет пагинацию и сериализует ответ
```

### 3.3. Компоненты

#### 3.3.1. `feed_strategies.py` — Стратегии сортировки

**Абстрактный класс `FeedSortingStrategy`:**
```python
class FeedSortingStrategy(ABC):
    @abstractmethod
    def get_queryset(self, user, base_queryset: QuerySet) -> QuerySet:
        """Возвращает отсортированный/отфильтрованный queryset."""
        pass
```

**Класс `OnlyFriendsStrategy`:**
- Фильтрует посты так, чтобы остались только посты от друзей пользователя.
- Сортирует по дате создания (новые первыми).
- Если нет друзей — возвращает пустой queryset.

**Класс `MostPopularStrategy`:**
- Сортирует по количеству реакций (DESC), затем по дате (DESC).
- Использует `annotate(reactions_count=Count("reactions"))`.

#### 3.3.2. `services.py` — Сервис ленты новостей

**Класс `NewsFeedService`:**
- `get_visible_posts(user)`: возвращает базовый QuerySet постов, доступных пользователю.
- `get_posts(user, base_queryset, strategy)`: применяет алгоритм стратегии к набору данных.

#### 3.3.3. `handlers.py` — Обработчик запросов

**Класс `GetPostsHandler`:**
- Метод `handle(user, feed_type)`:
    1. Валидирует `feed_type`.
    2. Получает `base_queryset` через `NewsFeedService`.
    3. Получает стратегию через фабрику.
    4. Возвращает результат работы сервиса со стратегией.
- Выбрасывает `ValueError` при неверном типе или попытке анонима запросить ленту друзей.

#### 3.3.4. `views.py` — Модификация View

**Модифицировать `PostListCreateView`:**
Переопределите метод `get_queryset` для поддержки `feed_type`. Это позволит сохранить встроенную пагинацию.

```python
def get_queryset(self):
    feed_type = self.request.query_params.get("feed_type", "most_popular")
    try:
        handler = GetPostsHandler()
        return handler.handle(self.request.user, feed_type)
    except ValueError as e:
        from rest_framework.exceptions import ValidationError
        raise ValidationError({"feed_type": str(e)})
```

## 4. Критерии выполнения

- [ ] (Шаг 0) Логика видимости вынесена в `NewsFeedService.get_visible_posts(user)`.
- [ ] Паттерн Strategy реализован корректно.
- [ ] Использована фабрика для создания стратегий.
- [ ] Переопределен `get_queryset` во View, пагинация DRF работает.
- [ ] Валидация `feed_type` возвращает 400 ошибку при неверных параметрах.
- [ ] Код следует SOLID, модели не перегружены логикой.

## 5. Подсказки

1. Помните про `TYPE_CHECKING` в `feed_strategies.py` для защиты от циклических импортов.
2. В `NewsFeedService.get_visible_posts` используйте те же `Q`-объекты, что были в `PostsFilterBackend`.
3. Если пользователь анонимный, `get_visible_posts` должен возвращать только публичные посты со статусом `CHECKED`.

---
**Удачи в реализации!** 🚀
