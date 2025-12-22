# Техническое задание: Разные типы постов с паттерном Factory Method

## 1. Описание задачи

Реализовать систему создания разных типов постов (текст, фото, видео, опрос) с использованием паттерна Factory Method. Каждый тип поста имеет свою логику валидации и отображения. Фабрика инкапсулирует логику создания нужного типа поста.

## 2. Структура файлов

```
posts/
├── models.py              # Модифицировать: добавить базовый Post и подтипы
│   ├── Post (абстрактная базовая модель)
│   ├── TextPost
│   ├── ImagePost
│   ├── VideoPost
│   └── PollPost
├── factories.py           # Создать новый файл с фабриками
│   ├── PostFactory (абстрактный класс)
│   ├── TextPostFactory
│   ├── ImagePostFactory
│   ├── VideoPostFactory
│   ├── PollPostFactory
│   └── PostFactoryRegistry (регистрация фабрик)
├── services.py            # Модифицировать: добавить PostCreationService
├── serializers.py         # Модифицировать: добавить сериализаторы для типов
├── handlers.py            # Модифицировать: добавить CreatePostHandler
├── views.py               # Модифицировать: PostListCreateView
└── urls.py                # Существующие URL (не изменять)
```

## 3. Детальные требования

### 3.1. Модели (models.py)

#### 3.1.1. Базовая модель Post (абстрактная)

**Класс `Post` (abstract=True):**
- Наследует от `models.Model`
- Общие поля:
  - `visibility` (CharField с choices: PUBLIC, PRIVATE, FRIENDS)
  - `author` (ForeignKey на CustomUser)
  - `tags` (ManyToManyField на Tag)
  - `status` (CharField с choices: NEW, CHECKED, BLOCKED)
  - `created_at`, `updated_at` (DateTimeField)
- Абстрактные методы (используйте `NotImplementedError`, т.к. `@abstractmethod` не работает в Django моделях):
  - `validate_content()` — валидация контента конкретного типа (должен выбрасывать `NotImplementedError` в базовом классе)
  - `get_display_content()` — форматирование для отображения (должен выбрасывать `NotImplementedError` в базовом классе)
- Метод `clean()` — вызывает `validate_content()` (используйте `clean()` вместо переопределения `save()` для валидации)
- Метод `save()` — вызывает `self.full_clean()` перед сохранением (это вызовет `clean()` и `validate_content()`)
- Meta: `abstract = True`

**Важно:** В Django моделях нельзя использовать `@abstractmethod` из `abc`. Вместо этого используйте `NotImplementedError`:
```python
def validate_content(self):
    raise NotImplementedError("Subclasses must implement validate_content()")
```

#### 3.1.2. TextPost

**Класс `TextPost(Post)`:**
- Дополнительное поле: `text_content` (TextField)
- `validate_content()`: проверяет, что текст не пустой и не превышает 5000 символов
- `get_display_content()`: возвращает текст с поддержкой markdown (опционально)

#### 3.1.3. ImagePost

**Класс `ImagePost(Post)`:**
- Дополнительные поля:
  - `image` (ImageField)
  - `caption` (TextField, опционально)
- `validate_content()`: проверяет наличие изображения, размер файла (макс. 10MB), формат (jpg, png, gif)
- `get_display_content()`: возвращает URL изображения и подпись

#### 3.1.4. VideoPost

**Класс `VideoPost(Post)`:**
- Дополнительные поля:
  - `video_url` (URLField)
  - `thumbnail` (ImageField, опционально)
  - `duration` (IntegerField в секундах, опционально)
- `validate_content()`: проверяет валидность URL, что это видео-хостинг (YouTube, Vimeo и т.д.)
- `get_display_content()`: возвращает embed-код для видео

#### 3.1.5. PollPost

**Класс `PollPost(Post)`:**
- Дополнительные поля:
  - `question` (CharField, макс. 200 символов)
  - `options` (JSONField) — список вариантов ответа
  - `expires_at` (DateTimeField, опционально)
- `validate_content()`: проверяет, что есть минимум 2 варианта ответа, максимум 10
- `get_display_content()`: возвращает вопрос и варианты ответа

**Важно:** 
- Используйте **Abstract base classes** в Django (Post с `abstract = True`). Это НЕ Multi-table inheritance.
- Multi-table inheritance — это когда базовая модель НЕ абстрактная (создается отдельная таблица для базовой модели).
- В нашем случае каждая подмодель будет иметь свою таблицу со всеми полями (общими + специфичными).
- Для получения всех постов используйте union querysets (см. раздел 3.6.1).

### 3.2. Фабрики (factories.py)

#### 3.2.1. Абстрактный класс PostFactory

**Класс `PostFactory(ABC)`:**
```python
class PostFactory(ABC):
    @abstractmethod
    def create_post(self, author, validated_data: dict) -> Post:
        """Создает и возвращает пост конкретного типа."""
        pass
    
    @abstractmethod
    def get_post_type(self) -> str:
        """Возвращает тип поста (например, 'text', 'image')."""
        pass
```

#### 3.2.2. Конкретные фабрики

**Класс `TextPostFactory(PostFactory)`:**
- `create_post()`: создает `TextPost` с валидацией `text_content`
- `get_post_type()`: возвращает `'text'`

**Класс `ImagePostFactory(PostFactory)`:**
- `create_post()`: создает `ImagePost` с обработкой загрузки изображения
- `get_post_type()`: возвращает `'image'`

**Класс `VideoPostFactory(PostFactory)`:**
- `create_post()`: создает `VideoPost` с валидацией URL
- `get_post_type()`: возвращает `'video'`

**Класс `PollPostFactory(PostFactory)`:**
- `create_post()`: создает `PollPost` с валидацией опций
- `get_post_type()`: возвращает `'poll'`

#### 3.2.3. Регистрация фабрик

**Класс `PostFactoryRegistry`:**
- Используйте паттерн Singleton для единого экземпляра регистра
- Словарь для регистрации фабрик: `{post_type: factory_instance}`
- Метод `register(post_type, factory)`: регистрирует фабрику
- Метод `get_factory(post_type) -> PostFactory`: возвращает фабрику по типу
- Метод `get_available_types() -> list[str]`: возвращает список доступных типов
- Выбрасывает `ValueError` при попытке получить несуществующую фабрику

**Реализация Singleton:**
```python
class PostFactoryRegistry:
    _instance = None
    _factories = {}
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def register(self, post_type: str, factory: PostFactory):
        self._factories[post_type] = factory
    
    def get_factory(self, post_type: str) -> PostFactory:
        if post_type not in self._factories:
            raise ValueError(f"Unknown post type: {post_type}")
        return self._factories[post_type]
    
    def get_available_types(self) -> list[str]:
        return list(self._factories.keys())
```

**Инициализация в `factories.py`:**
```python
# В конце файла
registry = PostFactoryRegistry()
registry.register('text', TextPostFactory())
registry.register('image', ImagePostFactory())
registry.register('video', VideoPostFactory())
registry.register('poll', PollPostFactory())
```

### 3.3. Сервисы (services.py)

#### 3.3.1. PostCreationService

**Класс `PostCreationService`:**
- Метод `create_post(author, post_type: str, data: dict) -> Post`:
  1. Получает фабрику через `PostFactoryRegistry.get_factory(post_type)` (используйте singleton instance: `PostFactoryRegistry()`)
  2. Вызывает `factory.create_post(author, data)` — фабрика создает объект, но НЕ сохраняет его
  3. Вызывает `post.full_clean()` для валидации (или фабрика может это делать)
  4. Сохраняет пост в БД через `post.save()`
  5. Возвращает созданный пост
- Выбрасывает `ValueError` при неверном типе поста
- Выбрасывает `ValidationError` при ошибках валидации

### 3.4. Сериализаторы (serializers.py)

#### 3.4.1. Базовый PostSerializer

**Класс `PostSerializer(serializers.ModelSerializer)`:**
- Общие поля: `visibility`, `author`, `tags`, `status`, `created_at`, `updated_at`
- Метод `to_representation()`: определяет тип поста по экземпляру и использует соответствующий сериализатор
- **Важно:** Поскольку `Post` — абстрактная модель, базовый сериализатор не может быть привязан к модели через `Meta.model`. Используйте `serializers.Serializer` или создайте отдельный базовый класс без `Meta.model`

**Альтернативный подход:**
```python
class BasePostSerializer(serializers.Serializer):
    """Базовый сериализатор без привязки к модели"""
    id = serializers.IntegerField(read_only=True)
    visibility = serializers.CharField()
    author_id = serializers.IntegerField(read_only=True)
    author_username = serializers.CharField(source='author.username', read_only=True)
    tags = serializers.StringRelatedField(many=True, read_only=True)
    status = serializers.CharField()
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)
```

**Или используйте полиморфные сериализаторы:**
- Каждый специализированный сериализатор наследуется от `serializers.ModelSerializer` и привязан к своей модели
- В View используйте `get_serializer_class()` для выбора нужного сериализатора

#### 3.4.2. Специализированные сериализаторы

**Класс `TextPostSerializer(PostSerializer)`:**
- Дополнительное поле: `text_content`

**Класс `ImagePostSerializer(PostSerializer)`:**
- Дополнительные поля: `image`, `caption`

**Класс `VideoPostSerializer(PostSerializer)`:**
- Дополнительные поля: `video_url`, `thumbnail`, `duration`

**Класс `PollPostSerializer(PostSerializer)`:**
- Дополнительные поля: `question`, `options`, `expires_at`

### 3.5. Обработчики (handlers.py)

#### 3.5.1. CreatePostHandler

**Класс `CreatePostHandler`:**
- Метод `handle(user, post_type: str, data: dict) -> Post`:
  1. Валидирует `post_type` (должен быть в списке доступных типов)
  2. Создает сервис `PostCreationService`
  3. Вызывает `service.create_post(user, post_type, data)`
  4. Возвращает созданный пост
- Выбрасывает `ValueError` при неверных данных

### 3.6. Представления (views.py)

#### 3.6.1. Модификация PostListCreateView

**Модифицировать метод `create()`:**
```python
def create(self, request, *args, **kwargs):
    post_type = request.data.get('post_type', 'text')  # По умолчанию text
    try:
        handler = CreatePostHandler()
        post = handler.handle(request.user, post_type, request.data)
        # Используем get_serializer_class() для выбора правильного сериализатора
        serializer_class = self.get_serializer_class()
        serializer = serializer_class(post)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    except ValueError as e:
        from rest_framework.exceptions import ValidationError
        raise ValidationError({'post_type': str(e)})
    except django.core.exceptions.ValidationError as e:
        from rest_framework.exceptions import ValidationError
        raise ValidationError(e.message_dict if hasattr(e, 'message_dict') else str(e))
```

**Модифицировать метод `get_queryset()`:**
- Должен возвращать все типы постов
- **Важно:** Поскольку `Post` — абстрактная модель, `Post.objects.all()` не будет работать
- Используйте union querysets:
```python
def get_queryset(self):
    from .models import TextPost, ImagePost, VideoPost, PollPost
    
    # Объединяем все типы постов (сначала сортируем, потом объединяем)
    # ВАЖНО: order_by нужно применять ДО union, т.к. union не поддерживает order_by после объединения
    queryset = TextPost.objects.all().order_by('-created_at').union(
        ImagePost.objects.all().order_by('-created_at'),
        VideoPost.objects.all().order_by('-created_at'),
        PollPost.objects.all().order_by('-created_at'),
        all=True
    )
    return queryset
```
- **Альтернативный вариант (рекомендуется):** создать кастомный Manager:
```python
# В models.py
class PostManager(models.Manager):
    def get_all_posts(self):
        from .models import TextPost, ImagePost, VideoPost, PollPost
        return TextPost.objects.all().union(
            ImagePost.objects.all(),
            VideoPost.objects.all(),
            PollPost.objects.all(),
            all=True
        ).order_by('-created_at')

# В базовой модели Post (абстрактной)
class Post(models.Model):
    # ... поля ...
    all_posts = PostManager()  # Кастомный manager
    
    class Meta:
        abstract = True

# В View
def get_queryset(self):
    return Post.all_posts.get_all_posts()
```

**Модифицировать `get_serializer_class()`:**
- Определяет тип поста и возвращает соответствующий сериализатор
- Для создания поста (POST): использует `post_type` из `request.data`
- Для получения поста (GET): определяет тип по экземпляру:
```python
def get_serializer_class(self):
    if self.request.method == 'POST':
        post_type = self.request.data.get('post_type', 'text')
        serializer_map = {
            'text': TextPostSerializer,
            'image': ImagePostSerializer,
            'video': VideoPostSerializer,
            'poll': PollPostSerializer,
        }
        return serializer_map.get(post_type, PostSerializer)
    
    # Для GET запросов определяем по экземпляру
    if hasattr(self, 'get_object'):
        try:
            obj = self.get_object()
            if isinstance(obj, TextPost):
                return TextPostSerializer
            elif isinstance(obj, ImagePost):
                return ImagePostSerializer
            elif isinstance(obj, VideoPost):
                return VideoPostSerializer
            elif isinstance(obj, PollPost):
                return PollPostSerializer
        except:
            pass
    
    return PostSerializer
```

### 3.7. API Endpoint

**Endpoint:** `POST /posts/` (существующий)

**Тело запроса:**
```json
{
  "post_type": "text",  // обязательное поле: "text", "image", "video", "poll"
  "visibility": "PUBLIC",
  "tags": [1, 2],
  // ... специфичные поля для каждого типа
}
```

**Примеры запросов:**

**TextPost:**
```json
{
  "post_type": "text",
  "text_content": "Привет, это текстовый пост!",
  "visibility": "PUBLIC"
}
```

**ImagePost:**
```json
{
  "post_type": "image",
  "image": "<file>",
  "caption": "Красивое фото",
  "visibility": "FRIENDS"
}
```

**VideoPost:**
```json
{
  "post_type": "video",
  "video_url": "https://www.youtube.com/watch?v=...",
  "thumbnail": "<file>",
  "duration": 120,
  "visibility": "PUBLIC"
}
```

**PollPost:**
```json
{
  "post_type": "poll",
  "question": "Какой ваш любимый язык программирования?",
  "options": ["Python", "JavaScript", "Java", "Go"],
  "expires_at": "2025-12-31T23:59:59Z",
  "visibility": "PUBLIC"
}
```

## 4. Поток данных

```
1. Пользователь → POST /posts/ с данными и post_type
2. View (PostListCreateView) → вызывает create()
3. View → вызывает CreatePostHandler.handle(user, post_type, data)
4. Handler → создает PostCreationService
5. Service → получает фабрику через PostFactoryRegistry.get_factory(post_type)
6. Factory → создает объект нужного типа (TextPost, ImagePost и т.д.)
7. Factory → вызывает validate_content() на созданном объекте
8. Service → сохраняет пост в БД
9. Handler → возвращает пост в View
10. View → сериализует через соответствующий сериализатор
11. View → возвращает Response с данными поста
```

## 5. Критерии выполнения

- [ ] Реализована абстрактная базовая модель `Post` с общими полями
- [ ] Созданы 4 подтипа: `TextPost`, `ImagePost`, `VideoPost`, `PollPost`
- [ ] Каждый подтип имеет свою логику валидации в `validate_content()`
- [ ] Каждый подтип имеет свою логику отображения в `get_display_content()`
- [ ] Паттерн Factory Method реализован корректно (абстрактный `PostFactory` + конкретные фабрики)
- [ ] Реализован `PostFactoryRegistry` для регистрации и получения фабрик
- [ ] `PostCreationService` использует фабрики для создания постов
- [ ] Создан `CreatePostHandler` для обработки запросов
- [ ] View модифицирован для поддержки разных типов постов
- [ ] Сериализаторы корректно обрабатывают разные типы постов
- [ ] Валидация возвращает ошибки 400 при неверных данных
- [ ] Код следует SOLID, логика создания инкапсулирована в фабриках

## 6. Важные замечания и потенциальные проблемы

### 6.1. Абстрактные модели vs Multi-table inheritance

**Проблема:** В задании указано использовать "Multi-table inheritance", но если `Post` — абстрактная модель (`abstract = True`), это НЕ Multi-table inheritance.

**Решение:**
- Используйте **Abstract base classes** (абстрактные модели) — это правильный подход для данной задачи
- Multi-table inheritance создает отдельную таблицу для базовой модели, что не нужно в нашем случае
- Каждая подмодель (TextPost, ImagePost и т.д.) будет иметь свою таблицу со всеми полями

### 6.2. Получение всех постов разных типов

**Проблема:** `Post.objects.all()` не работает для абстрактных моделей.

**Решение:**
- Используйте `union()` querysets для объединения всех типов постов
- Или создайте кастомный Manager, который возвращает union всех подтипов
- Учтите, что union querysets имеют ограничения (нельзя использовать `order_by` до union)

### 6.3. Сериализация разных типов постов

**Проблема:** Базовый `PostSerializer` не может быть привязан к абстрактной модели через `Meta.model`.

**Решение:**
- Каждый специализированный сериализатор привязывается к своей конкретной модели
- В View используйте `get_serializer_class()` для выбора нужного сериализатора
- Для GET запросов определяйте тип поста через `isinstance()`

### 6.4. Миграция существующих данных

**Проблема:** В текущей модели `Post` есть поле `content`, которое нужно удалить или мигрировать.

**Решение:**
- Создайте data migration для переноса данных из `Post.content` в `TextPost.text_content`
- Выполните миграцию перед удалением поля `content`
- Учтите, что все существующие посты станут `TextPost`

### 6.5. Валидация в Django моделях

**Проблема:** Нельзя использовать `@abstractmethod` в Django моделях.

**Решение:**
- Используйте `NotImplementedError` в базовом классе
- Используйте метод `clean()` для валидации (стандартный подход Django)
- Вызывайте `self.full_clean()` в методе `save()` для автоматической валидации

## 7. Подсказки

1. **Abstract base classes в Django:**
   - Базовая модель должна иметь `abstract = True` в Meta
   - Подтипы наследуются от базовой модели
   - Django создаст отдельные таблицы для каждого подтипа (каждая таблица содержит все поля: общие + специфичные)
   - Это НЕ Multi-table inheritance (который создает отдельную таблицу для базовой модели)

2. **Валидация в моделях:**
   - Используйте метод `clean()` для валидации (это стандартный подход в Django)
   - В `clean()` вызывайте `validate_content()`
   - Переопределите `save()` для вызова `self.full_clean()` (это вызовет `clean()`)
   - Используйте `django.core.exceptions.ValidationError` для ошибок валидации
   - Пример:
   ```python
   def clean(self):
       super().clean()
       self.validate_content()
   
   def save(self, *args, **kwargs):
       self.full_clean()  # Вызывает clean() и validate_content()
       super().save(*args, **kwargs)
   ```

3. **Фабрики и регистрация:**
   - Фабрики должны быть stateless (можно использовать singleton или создавать новые экземпляры)
   - Регистрация фабрик должна происходить при импорте модуля
   - Используйте Singleton паттерн для `PostFactoryRegistry`, чтобы гарантировать единый экземпляр
   - Фабрики создают объекты, но НЕ сохраняют их в БД (сохранение делает сервис)

4. **Сериализаторы:**
   - Поскольку `Post` — абстрактная модель, каждый специализированный сериализатор должен быть привязан к своей конкретной модели
   - В View используйте `get_serializer_class()` для выбора нужного сериализатора по типу запроса
   - Для GET запросов определяйте тип поста через `isinstance(obj, TextPost)` и т.д.
   - Можно использовать `polymorphic_serializer` из `drf-polymorphic` (опционально, но требует установки пакета)

5. **Миграции:**
   - После создания моделей выполните `python manage.py makemigrations`
   - Проверьте, что созданы миграции для всех подтипов (TextPost, ImagePost, VideoPost, PollPost)
   - **Важно:** Существующее поле `content` в модели `Post` нужно будет удалить или мигрировать данные
   - Рекомендуется создать data migration для переноса данных из старого `Post.content` в `TextPost.text_content` (если есть существующие посты)

6. **Тестирование:**
   - Напишите тесты для каждой фабрики
   - Проверьте валидацию каждого типа поста
   - Проверьте создание постов через API
   - Проверьте union queryset в `get_queryset()` для получения всех типов постов
   - Проверьте работу `PostFactoryRegistry` (singleton, регистрация, получение фабрик)

7. **Миграция существующих данных:**
   - Если в базе уже есть посты с полем `content`, создайте data migration
   - Перенесите данные из `Post.content` в `TextPost.text_content`
   - Удалите старое поле `content` после миграции данных

## 8. Дополнительные задания (опционально)

- [ ] Добавить поддержку редактирования постов (только для автора)
- [ ] Реализовать удаление постов с проверкой прав
- [ ] Добавить фильтрацию по типу поста в GET /posts/?post_type=text
- [ ] Реализовать статистику по типам постов (сколько текстовых, фото и т.д.)

---

**Удачи в реализации!** 🚀

