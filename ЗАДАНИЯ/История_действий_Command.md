# Техническое задание: История действий с возможностью отмены (Command Pattern)

## 1. Описание задачи

Реализовать систему истории действий с возможностью отмены и повтора операций над постами, используя паттерн Command. Пользователь должен иметь возможность:
- Редактировать посты
- Удалять посты (мягкое удаление)
- Восстанавливать удаленные посты
- **Отменять последние 10 действий** над конкретным постом (undo)
- **Повторять отмененные действия** (redo)
- Просматривать историю действий над постом

## 2. Структура файлов

```
posts/
├── models.py              # Добавить deleted_at в Post (модель истории не нужна - всё в Redis)
├── handlers.py            # Добавить UpdatePostHandler, DeletePostHandler, RestorePostHandler, UndoPostActionHandler, RedoPostActionHandler
├── services.py            # Добавить CommandHistoryService (управление undo/redo стеками и историей в Redis)
├── commands.py            # Создать новый файл с командами
│   ├── PostCommand (абстрактный класс)
│   ├── UpdatePostCommand
│   ├── DeletePostCommand
│   ├── RestorePostCommand
│   └── CommandInvoker (с поддержкой undo/redo стека)
├── views.py               # Модифицировать PostDetailView, добавить UndoPostActionView, RedoPostActionView, PostHistoryView
└── urls.py                # Добавить маршруты для undo, redo, history
```

## 3. Детальные требования

### 3.0. Шаг 0: Подготовка (Soft Delete + Redis)
Прежде чем внедрять паттерн Command, необходимо реализовать "мягкое удаление" постов и убедиться, что Redis доступен.

**Задача 1:** Модифицировать модель `Post` для поддержки soft delete.

1. Добавьте поле `deleted_at` типа `DateTimeField(null=True, blank=True)` в модель `Post`.
2. Создайте миграцию для нового поля.
3. Обновите все QuerySet'ы, чтобы по умолчанию исключать удаленные посты (используйте `Manager` или фильтр в `get_queryset`).

**Задача 2:** Убедитесь, что Redis доступен.

1. В проекте уже настроен Redis (см. `settings.py` и `docker-compose.yml`).
2. Убедитесь, что Redis запущен: `docker-compose up redis` или проверьте подключение.
3. Для работы с Redis используйте `django.core.cache` (проект использует `django-redis`, который уже установлен).

### 3.1. API Endpoints

**Существующие:**
- `PUT/PATCH /posts/<id>/` — редактирование поста
- `DELETE /posts/<id>/` — удаление поста (теперь soft delete)

**Новые:**
- `POST /posts/<id>/restore/` — восстановление удаленного поста
- `POST /posts/<id>/undo/` — **отмена последнего действия над постом** (из последних 10)
- `POST /posts/<id>/redo/` — **повтор отмененного действия**
- `GET /posts/<id>/history/` — история последних 10 действий над постом

**Примеры запросов:**
```
PUT /posts/1/               # Редактирование поста (меняет контент)
DELETE /posts/1/           # Мягкое удаление поста
POST /posts/1/restore/      # Восстановление поста
POST /posts/1/undo/        # Отменить последнее действие (редактирование/удаление/восстановление)
POST /posts/1/redo/        # Повторить отмененное действие
GET /posts/1/history/      # История последних 10 действий над постом
```

### 3.2. Поток данных

**Редактирование поста:**
```
1. Пользователь → PUT /posts/1/ (новый контент)
2. View → вызывает UpdatePostHandler.handle(user, post_id, new_content)
3. Handler → создает UpdatePostCommand (сохраняет старый контент)
4. Handler → передает команду в CommandInvoker
5. Invoker → выполняет команду (обновляет контент)
6. Invoker → добавляет команду в undo-стек (максимум 10)
7. Invoker → очищает redo-стек (новое действие отменяет возможность redo)
8. Invoker → добавляет запись в историю в Redis
9. View → возвращает успешный ответ
```

**Отмена действия (undo):**
```
1. Пользователь → POST /posts/1/undo/
2. View → вызывает UndoPostActionHandler.handle(user, post_id)
3. Handler → получает последнюю команду из undo-стека через CommandHistoryService
4. Handler → вызывает command.undo()
5. Handler → перемещает команду из undo-стека в redo-стек
6. Handler → добавляет запись в историю в Redis
7. View → возвращает успешный ответ
```

**Повтор действия (redo):**
```
1. Пользователь → POST /posts/1/redo/
2. View → вызывает RedoPostActionHandler.handle(user, post_id)
3. Handler → получает последнюю команду из redo-стека через CommandHistoryService
4. Handler → вызывает command.execute()
5. Handler → перемещает команду из redo-стека обратно в undo-стек
6. Handler → добавляет запись в историю в Redis
7. View → возвращает успешный ответ
```

### 3.3. Компоненты

#### 3.3.1. `models.py` — Модификация модели Post

**Модифицировать модель `Post`:**
- Добавить поле `deleted_at = models.DateTimeField(null=True, blank=True)`
- Обновить `Manager` или `get_queryset` во View, чтобы исключать удаленные посты

**Важно:** История действий хранится **только в Redis**, модель в БД не нужна. История автоматически удаляется через 24 часа (TTL).

#### 3.3.2. `commands.py` — Команды (Command Pattern)

**Абстрактный класс `PostCommand`:**
```python
class PostCommand(ABC):
    @abstractmethod
    def execute(self) -> bool:
        """Выполняет команду. Возвращает True при успехе."""
        pass
    
    @abstractmethod
    def undo(self) -> bool:
        """Отменяет действие команды. Возвращает True при успехе."""
        pass
    
    @abstractmethod
    def get_action_type(self) -> str:
        """Возвращает тип действия для истории."""
        pass
    
    @abstractmethod
    def get_post(self) -> Post:
        """Возвращает пост, над которым выполняется команда."""
        pass
```

**Класс `UpdatePostCommand`:**
- В конструкторе: принимает `post`, `new_content` и `old_content` (для возможности десериализации из Redis). Сохраняет все три значения как атрибуты класса.
- В `execute()`: устанавливает `post.content = new_content`, сохраняет пост через `post.save()`.
- В `undo()`: восстанавливает `post.content = old_content`, сохраняет пост через `post.save()`.
- В `get_action_type()`: возвращает строку `"UPDATE"`.
- **Важно:** `old_content` и `new_content` должны быть сохранены как атрибуты (`self._old_content`, `self._new_content`), чтобы их можно было сериализовать для Redis.

**Класс `DeletePostCommand`:**
- В `execute()`: устанавливает `post.deleted_at = timezone.now()`, сохраняет пост.
- В `undo()`: сбрасывает `post.deleted_at = None`, сохраняет пост.
- В `get_action_type()`: возвращает строку `"DELETE"`.

**Класс `RestorePostCommand`:**
- В `execute()`: сбрасывает `post.deleted_at = None`, сохраняет пост.
- В `undo()`: устанавливает `post.deleted_at = timezone.now()`, сохраняет пост.
- В `get_action_type()`: возвращает строку `"RESTORE"`.

**Класс `CommandInvoker`:**
```python
class CommandInvoker:
    def __init__(self, history_service: CommandHistoryService):
        self._history_service = history_service
    
    def execute_command(self, command: PostCommand, user: CustomUser) -> bool:
        """
        Выполняет команду и добавляет её в undo-стек.
        
        Args:
            command: Команда для выполнения
            user: Пользователь, выполняющий команду
            
        Returns:
            True если команда выполнена успешно
        """
        # 1. Выполнить команду
        # 2. Добавить команду в undo-стек через history_service
        # 3. Очистить redo-стек (новое действие отменяет возможность redo)
        # 4. Добавить запись в историю через history_service.add_to_history()
        # 5. Вернуть результат
```

#### 3.3.3. `services.py` — Сервисы

**Класс `CommandHistoryService`:**
```python
from django.core.cache import cache
import json
from typing import Optional

class CommandHistoryService:
    """
    Управляет undo/redo стеками для каждого поста.
    Хранит максимум 10 команд в undo-стеке.
    Использует Redis для хранения стека команд.
    """
    
    # Префиксы для ключей Redis
    UNDO_STACK_PREFIX = "post:undo:{post_id}"
    REDO_STACK_PREFIX = "post:redo:{post_id}"
    HISTORY_PREFIX = "post:history:{post_id}"  # История действий для просмотра
    MAX_STACK_SIZE = 10
    MAX_HISTORY_SIZE = 10  # Максимум записей в истории
    # TTL для ключей (24 часа) - история автоматически удаляется
    STACK_TTL = 86400
    
    def _get_undo_key(self, post_id: int) -> str:
        """Возвращает ключ Redis для undo-стека поста."""
        return self.UNDO_STACK_PREFIX.format(post_id=post_id)
    
    def _get_redo_key(self, post_id: int) -> str:
        """Возвращает ключ Redis для redo-стека поста."""
        return self.REDO_STACK_PREFIX.format(post_id=post_id)
    
    def _get_history_key(self, post_id: int) -> str:
        """Возвращает ключ Redis для истории действий поста."""
        return self.HISTORY_PREFIX.format(post_id=post_id)
    
    def _serialize_command(self, command: PostCommand) -> dict:
        """
        Сериализует команду для хранения в Redis.
        
        Возвращает словарь с данными команды (тип, параметры).
        """
        # 1. Определить тип команды (UpdatePostCommand, DeletePostCommand, etc.)
        # 2. Извлечь необходимые данные для восстановления команды:
        #    - Для UpdatePostCommand: post_id, old_content, new_content
        #    - Для DeletePostCommand: post_id
        #    - Для RestorePostCommand: post_id
        # 3. Вернуть словарь с типом и данными
    
    def _deserialize_command(self, data: dict) -> PostCommand:
        """
        Десериализует команду из Redis.
        
        Создает объект команды на основе сохраненных данных.
        """
        # 1. Определить тип команды из data['command_type']
        # 2. Получить пост из БД по post_id
        # 3. Создать соответствующий объект команды
        # 4. Вернуть команду
    
    def add_to_undo_stack(self, post_id: int, command: PostCommand):
        """
        Добавляет команду в undo-стек поста в Redis.
        Если стек превышает 10 элементов, удаляет самый старый.
        """
        # 1. Сериализовать команду
        # 2. Получить текущий стек из Redis (список)
        # 3. Добавить команду в конец списка
        # 4. Если длина > 10, удалить первый элемент (самый старый)
        # 5. Сохранить обновленный стек в Redis с TTL
        # 6. Очистить redo-стек для этого поста
    
    def pop_from_undo_stack(self, post_id: int) -> Optional[PostCommand]:
        """Извлекает последнюю команду из undo-стека в Redis."""
        # 1. Получить undo-стек из Redis
        # 2. Если стек пуст, вернуть None
        # 3. Извлечь последний элемент (pop)
        # 4. Сохранить обновленный стек в Redis
        # 5. Десериализовать команду и вернуть её
    
    def add_to_redo_stack(self, post_id: int, command: PostCommand):
        """Добавляет команду в redo-стек поста в Redis."""
        # 1. Сериализовать команду
        # 2. Получить текущий redo-стек из Redis
        # 3. Добавить команду в конец списка
        # 4. Сохранить обновленный стек в Redis с TTL
    
    def pop_from_redo_stack(self, post_id: int) -> Optional[PostCommand]:
        """Извлекает последнюю команду из redo-стека в Redis."""
        # 1. Получить redo-стек из Redis
        # 2. Если стек пуст, вернуть None
        # 3. Извлечь последний элемент (pop)
        # 4. Сохранить обновленный стек в Redis
        # 5. Десериализовать команду и вернуть её
    
    def clear_redo_stack(self, post_id: int):
        """Очищает redo-стек для поста в Redis."""
        # Удалить ключ redo-стека из Redis
    
    def add_to_history(self, post_id: int, user_id: int, action_type: str, old_content: str = None):
        """
        Добавляет запись в историю действий поста в Redis.
        
        Args:
            post_id: ID поста
            user_id: ID пользователя, выполнившего действие
            action_type: Тип действия ('UPDATE', 'DELETE', 'RESTORE', 'UNDO', 'REDO')
            old_content: Старый контент (только для UPDATE)
        """
        # 1. Получить текущую историю из Redis (список словарей)
        # 2. Создать новую запись: {
        #     'action_type': action_type,
        #     'user_id': user_id,
        #     'performed_at': timezone.now().isoformat(),
        #     'old_content': old_content  # только для UPDATE
        # }
        # 3. Добавить запись в начало списка
        # 4. Если длина > 10, удалить последний элемент (самый старый)
        # 5. Сохранить обновленную историю в Redis с TTL
    
    def get_post_history(self, post_id: int) -> list[dict]:
        """
        Возвращает историю действий над постом из Redis.
        
        Returns:
            Список словарей с информацией о действиях (от новых к старым)
        """
        # 1. Получить историю из Redis
        # 2. Вернуть список (или пустой список, если истории нет)
```

#### 3.3.4. `handlers.py` — Обработчики запросов

**Класс `UpdatePostHandler`:**
```python
class UpdatePostHandler:
    def handle(self, user, post_id: int, new_content: str) -> tuple[bool, str]:
        """
        Обрабатывает редактирование поста.
        
        Returns:
            (success: bool, error_message: str)
        """
        # 1. Получить пост (убедиться, что он не удален)
        # 2. Проверить права (только автор может редактировать)
        # 3. Проверить, что контент действительно изменился
        # 4. Создать UpdatePostCommand
        # 5. Выполнить через CommandInvoker
        # 6. Вернуть результат
```

**Класс `DeletePostHandler`:**
```python
class DeletePostHandler:
    def handle(self, user, post_id: int) -> tuple[bool, str]:
        """
        Обрабатывает удаление поста.
        
        Returns:
            (success: bool, error_message: str)
        """
        # 1. Получить пост (убедиться, что он не удален)
        # 2. Проверить права (только автор может удалить)
        # 3. Создать DeletePostCommand
        # 4. Выполнить через CommandInvoker
        # 5. Вернуть результат
```

**Класс `RestorePostHandler`:**
```python
class RestorePostHandler:
    def handle(self, user, post_id: int) -> tuple[bool, str]:
        """
        Обрабатывает восстановление поста.
        
        Returns:
            (success: bool, error_message: str)
        """
        # 1. Получить пост (включая удаленные)
        # 2. Проверить, что пост действительно удален
        # 3. Проверить права (только автор может восстановить)
        # 4. Создать RestorePostCommand
        # 5. Выполнить через CommandInvoker
        # 6. Вернуть результат
```

**Класс `UndoPostActionHandler`:**
```python
class UndoPostActionHandler:
    def handle(self, user, post_id: int) -> tuple[bool, str]:
        """
        Отменяет последнее действие над постом.
        
        Returns:
            (success: bool, error_message: str)
        """
        # 1. Получить пост
        # 2. Проверить права (только автор может отменять)
        # 3. Получить последнюю команду из undo-стека через CommandHistoryService
        # 4. Если команды нет → вернуть ошибку "Нет действий для отмены"
        # 5. Вызвать command.undo()
        # 6. Переместить команду из undo-стека в redo-стек
        # 7. Добавить запись UNDO в историю через CommandHistoryService.add_to_history()
        # 8. Вернуть результат
```

**Класс `RedoPostActionHandler`:**
```python
class RedoPostActionHandler:
    def handle(self, user, post_id: int) -> tuple[bool, str]:
        """
        Повторяет отмененное действие над постом.
        
        Returns:
            (success: bool, error_message: str)
        """
        # 1. Получить пост
        # 2. Проверить права (только автор может повторять)
        # 3. Получить последнюю команду из redo-стека через CommandHistoryService
        # 4. Если команды нет → вернуть ошибку "Нет действий для повтора"
        # 5. Вызвать command.execute()
        # 6. Переместить команду из redo-стека обратно в undo-стек
        # 7. Добавить запись REDO в историю через CommandHistoryService.add_to_history()
        # 8. Вернуть результат
```

#### 3.3.5. `views.py` — Модификация View

**Модифицировать `PostDetailView.update()`:**
```python
def update(self, request, *args, **kwargs):
    instance = self.get_object()
    serializer = self.get_serializer(instance, data=request.data, partial=kwargs.get('partial', False))
    serializer.is_valid(raise_exception=True)
    
    # Сохраняем старый контент ДО обновления
    old_content = instance.content
    new_content = serializer.validated_data.get('content')
    
    # Если контент изменился, используем handler с командами
    if new_content and new_content != old_content:
        handler = UpdatePostHandler()
        success, error_message = handler.handle(request.user, instance.id, new_content)
        
        if not success:
            return Response(
                {"detail": error_message},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Обновляем instance из БД, чтобы получить актуальные данные
        instance.refresh_from_db()
    
    # Для других полей (tags, visibility и т.д.) используем стандартный serializer
    # Но только если контент не менялся или handler уже обновил его
    if not (new_content and new_content != old_content):
        serializer.save()
    
    return Response(serializer.data)
```

**Модифицировать `PostDetailView.destroy()`:**
```python
def destroy(self, request, *args, **kwargs):
    instance = self.get_object()
    handler = DeletePostHandler()
    success, error_message = handler.handle(request.user, instance.id)
    
    if not success:
        return Response(
            {"detail": error_message},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    return Response({"detail": "Post deleted."}, status=status.HTTP_204_NO_CONTENT)
```

**Добавить `PostRestoreView`:**
```python
class PostRestoreView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsNotBanned]
    
    def post(self, request, pk: int):
        handler = RestorePostHandler()
        success, error_message = handler.handle(request.user, pk)
        
        if not success:
            return Response(
                {"detail": error_message},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        return Response({"detail": "Post restored."}, status=status.HTTP_200_OK)
```

**Добавить `UndoPostActionView`:**
```python
class UndoPostActionView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsNotBanned]
    
    def post(self, request, pk: int):
        handler = UndoPostActionHandler()
        success, error_message = handler.handle(request.user, pk)
        
        if not success:
            return Response(
                {"detail": error_message},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        return Response({"detail": "Action undone."}, status=status.HTTP_200_OK)
```

**Добавить `RedoPostActionView`:**
```python
class RedoPostActionView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsNotBanned]
    
    def post(self, request, pk: int):
        handler = RedoPostActionHandler()
        success, error_message = handler.handle(request.user, pk)
        
        if not success:
            return Response(
                {"detail": error_message},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        return Response({"detail": "Action redone."}, status=status.HTTP_200_OK)
```

**Добавить `PostHistoryView`:**
```python
class PostHistoryView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsNotBanned]
    
    def get(self, request, pk: int):
        post = get_object_or_404(Post, pk=pk)
        
        # Проверка прав: только автор может видеть историю
        if post.author != request.user:
            raise PermissionDenied("You can only view history of your own posts.")
        
        # Получаем историю из Redis
        history_service = CommandHistoryService()
        history = history_service.get_post_history(pk)
        
        return Response({
            "post_id": pk,
            "history": history,
            "count": len(history)
        })
```

## 4. Критерии выполнения

- [ ] (Шаг 0) Реализовано мягкое удаление (поле `deleted_at` в модели `Post`).
- [ ] Удаленные посты исключаются из обычных QuerySet'ов.
- [ ] Паттерн Command реализован корректно (Abstract Command → Concrete Commands).
- [ ] Команды поддерживают `execute()` и `undo()`.
- [ ] `CommandHistoryService` управляет undo/redo стеками в Redis (максимум 10 команд в undo).
- [ ] Команды корректно сериализуются и десериализуются для хранения в Redis.
- [ ] `CommandInvoker` выполняет команды и управляет стеками.
- [ ] История действий хранится в Redis (не в БД), автоматически удаляется через 24 часа.
- [ ] Реализованы хендлеры для всех операций (update, delete, restore, undo, redo).
- [ ] Добавлены новые API endpoints (restore, undo, redo, history).
- [ ] Проверка прав доступа (только автор может выполнять действия над своими постами).
- [ ] При новом действии очищается redo-стек.
- [ ] Код следует SOLID принципам.

## 5. Подсказки

1. **Хранение стека команд в Redis:**
   - В проекте уже настроен Redis (см. `settings.py` → `REDIS_URL` и `docker-compose.yml`).
   - Используйте `django.core.cache` для работы с Redis (проект использует `django-redis`).
   - Пример подключения:
     ```python
     from django.core.cache import cache
     
     # Сохранение списка в Redis
     cache.set("my_key", [1, 2, 3], timeout=3600)
     
     # Получение списка
     data = cache.get("my_key", [])
     ```
   - **Структура ключей:**
     - `post:undo:{post_id}` — undo-стек для поста
     - `post:redo:{post_id}` — redo-стек для поста
   - **Сериализация команд:** Команды нельзя хранить напрямую в Redis. Нужно сериализовать их в словарь с данными (тип команды, post_id, old_content для UpdatePostCommand и т.д.), а при извлечении — десериализовать обратно в объект команды.
   - **Использование списков:** Redis поддерживает операции `lpush`, `rpush`, `lpop`, `rpop`, но через `django.core.cache` проще работать со списками Python: получать весь список, модифицировать его и сохранять обратно.
   - **TTL (время жизни):** Устанавливайте TTL для ключей (например, 24 часа), чтобы они автоматически удалялись, если пост был удален навсегда.

2. **Ограничение стека:** При добавлении команды в undo-стек проверяйте длину. Если > 10, удаляйте самый старый элемент (первый в списке).

3. **Очистка redo:** При выполнении нового действия (не undo/redo) обязательно очищайте redo-стек для поста.

4. **Получение удаленных постов:** Для восстановления используйте `Post.objects.get(pk=post_id)` без фильтрации по `deleted_at`.

5. **Проверка изменений:** В `UpdatePostHandler` проверяйте, что новый контент действительно отличается от старого, чтобы не создавать лишние команды.

6. **Транзакции:** Используйте `@transaction.atomic` для операций undo/redo, чтобы обеспечить целостность данных.

7. **История в Redis:** История действий хранится в Redis по ключу `post:history:{post_id}` как список словарей. Каждая запись содержит: `action_type`, `user_id`, `performed_at` (ISO формат), `old_content` (только для UPDATE). Максимум 10 записей, автоматическое удаление через 24 часа.

8. **Обновление instance:** После выполнения команды через handler используйте `instance.refresh_from_db()` для получения актуальных данных из БД перед возвратом ответа.

9. **Работа с Redis через django.core.cache:**
   - `cache.get(key, default)` — получить значение (если нет, вернет default).
   - `cache.set(key, value, timeout)` — сохранить значение с TTL.
   - `cache.delete(key)` — удалить ключ.
   - Важно: `cache.get()` возвращает `None`, если ключ не существует, поэтому всегда указывайте default значение (например, `[]` для списков).

10. **Пример сериализации UpdatePostCommand:**
    ```python
    def _serialize_command(self, command: PostCommand) -> dict:
        if isinstance(command, UpdatePostCommand):
            return {
                'command_type': 'UpdatePostCommand',
                'post_id': command.get_post().id,
                'old_content': command._old_content,  # Атрибут, сохраненный в конструкторе
                'new_content': command._new_content  # Атрибут, сохраненный в конструкторе
            }
        elif isinstance(command, DeletePostCommand):
            return {
                'command_type': 'DeletePostCommand',
                'post_id': command.get_post().id
            }
        elif isinstance(command, RestorePostCommand):
            return {
                'command_type': 'RestorePostCommand',
                'post_id': command.get_post().id
            }
    ```

11. **Пример десериализации:**
    ```python
    def _deserialize_command(self, data: dict) -> PostCommand:
        post = Post.objects.get(pk=data['post_id'])
        
        if data['command_type'] == 'UpdatePostCommand':
            # Конструктор: UpdatePostCommand(post, new_content, old_content)
            return UpdatePostCommand(
                post, 
                data['new_content'], 
                data['old_content']
            )
        elif data['command_type'] == 'DeletePostCommand':
            return DeletePostCommand(post)
        elif data['command_type'] == 'RestorePostCommand':
            return RestorePostCommand(post)
    ```

12. **Обработка ошибок Redis:** Оберните операции с Redis в try/except, чтобы обработать случаи, когда Redis недоступен. Можно вернуть пустой список или логировать ошибку.

13. **Формат истории в Redis:** История хранится как список словарей:
    ```python
    [
        {
            'action_type': 'UPDATE',
            'user_id': 1,
            'performed_at': '2024-01-15T10:30:00+00:00',
            'old_content': 'Старый текст'
        },
        {
            'action_type': 'DELETE',
            'user_id': 1,
            'performed_at': '2024-01-15T10:35:00+00:00'
        }
    ]
    ```
    Используйте `timezone.now().isoformat()` для сохранения времени в ISO формате.

14. **Упрощение архитектуры:** Поскольку история хранится только в Redis, не нужны:
    - Модель `PostActionHistory` в БД
    - Миграции для истории
    - `PostActionService` (если он только для работы с БД)
    - Сериализатор для истории (можно вернуть JSON напрямую)

## 6. Дополнительные материалы

- Паттерн Command: `examples/patterns/command/` (если есть)
- Примеры Handler/Service: `posts/handlers.py`, `posts/services.py`

---
**Удачи в реализации!** 🚀
