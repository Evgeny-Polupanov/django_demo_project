from typing import Optional
import time
import os


# === Плохая реализация без использования Proxy ===

class Image:
    """Плохая реализация - прямое обращение к изображению без прокси"""
    
    def __init__(self, filename: str):
        self.filename = filename
        # ПРОБЛЕМА 1: Изображение загружается сразу при создании объекта
        # даже если оно не нужно
        print(f"[Image] Загрузка изображения {filename}...")
        time.sleep(0.5)  # Имитация медленной загрузки
        
        self._width = 1920
        self._height = 1080
        self._file_size = 2_500_000
        self._loaded = True
        print(f"[Image] Изображение {filename} загружено")
    
    def display(self) -> str:
        """Отображает изображение"""
        # ПРОБЛЕМА 2: Нет кэширования, каждый раз обращение к данным
        return f"Отображение изображения {self.filename} ({self._width}x{self._height})"
    
    def get_size(self) -> tuple[int, int]:
        """Возвращает размер изображения"""
        # ПРОБЛЕМА 3: Нет кэширования результатов
        return (self._width, self._height)
    
    def get_file_size(self) -> int:
        """Возвращает размер файла"""
        return self._file_size


# === Проблема: смешивание логики контроля доступа с бизнес-логикой ===
class ImageWithAccessControl:
    """Плохая реализация - контроль доступа смешан с бизнес-логикой"""
    
    def __init__(self, filename: str, user_role: str):
        self.filename = filename
        self.user_role = user_role
        # ПРОБЛЕМА 4: Изображение загружается даже если доступ запрещен
        print(f"[ImageWithAccessControl] Загрузка изображения {filename}...")
        time.sleep(0.5)
        
        self._width = 1920
        self._height = 1080
        self._file_size = 2_500_000
        self._loaded = True
        print(f"[ImageWithAccessControl] Изображение {filename} загружено")
    
    def display(self) -> str:
        """Отображает изображение с проверкой доступа"""
        # ПРОБЛЕМА 5: Логика контроля доступа смешана с бизнес-логикой
        if self.user_role != "admin":
            return f"Ошибка: доступ запрещен для роли '{self.user_role}'"
        return f"Отображение изображения {self.filename} ({self._width}x{self._height})"
    
    def get_size(self) -> tuple[int, int]:
        """Возвращает размер с проверкой доступа"""
        # ПРОБЛЕМА 6: Дублирование проверки доступа в каждом методе
        if self.user_role != "admin":
            raise PermissionError(f"Доступ запрещен для роли '{self.user_role}'")
        return (self._width, self._height)
    
    def get_file_size(self) -> int:
        """Возвращает размер файла с проверкой доступа"""
        # ПРОБЛЕМА 7: Еще одно дублирование проверки доступа
        if self.user_role != "admin":
            raise PermissionError(f"Доступ запрещен для роли '{self.user_role}'")
        return self._file_size


# === Проблема: логирование смешано с бизнес-логикой ===
class ImageWithLogging:
    """Плохая реализация - логирование смешано с бизнес-логикой"""
    
    def __init__(self, filename: str):
        self.filename = filename
        self._access_log: list[str] = []
        # ПРОБЛЕМА 8: Изображение загружается сразу
        print(f"[ImageWithLogging] Загрузка изображения {filename}...")
        time.sleep(0.5)
        
        self._width = 1920
        self._height = 1080
        self._file_size = 2_500_000
        self._loaded = True
        print(f"[ImageWithLogging] Изображение {filename} загружено")
    
    def _log(self, operation: str) -> None:
        """Логирует операцию"""
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {operation} для {self.filename}"
        self._access_log.append(log_entry)
        print(log_entry)
    
    def display(self) -> str:
        """Отображает изображение с логированием"""
        # ПРОБЛЕМА 9: Логирование смешано с бизнес-логикой
        self._log("display()")
        return f"Отображение изображения {self.filename} ({self._width}x{self._height})"
    
    def get_size(self) -> tuple[int, int]:
        """Возвращает размер с логированием"""
        # ПРОБЛЕМА 10: Дублирование логирования в каждом методе
        self._log("get_size()")
        return (self._width, self._height)
    
    def get_file_size(self) -> int:
        """Возвращает размер файла с логированием"""
        # ПРОБЛЕМА 11: Еще одно дублирование логирования
        self._log("get_file_size()")
        return self._file_size
    
    def get_access_log(self) -> list[str]:
        """Возвращает лог обращений"""
        return self._access_log.copy()


# === Проблема: все смешано вместе ===
class ImageWithEverything:
    """Плохая реализация - все смешано в одном классе"""
    
    def __init__(self, filename: str, user_role: str, enable_logging: bool = False):
        self.filename = filename
        self.user_role = user_role
        self.enable_logging = enable_logging
        self._access_log: list[str] = []
        
        # ПРОБЛЕМА 12: Изображение загружается всегда, даже если не нужно
        print(f"[ImageWithEverything] Загрузка изображения {filename}...")
        time.sleep(0.5)
        
        self._width = 1920
        self._height = 1080
        self._file_size = 2_500_000
        self._loaded = True
        print(f"[ImageWithEverything] Изображение {filename} загружено")
    
    def _check_access(self) -> bool:
        """Проверяет доступ"""
        return self.user_role == "admin"
    
    def _log(self, operation: str) -> None:
        """Логирует операцию"""
        if not self.enable_logging:
            return
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {operation} для {self.filename}"
        self._access_log.append(log_entry)
        print(log_entry)
    
    def display(self) -> str:
        """Отображает изображение"""
        # ПРОБЛЕМА 13: Все смешано - логирование, контроль доступа, бизнес-логика
        self._log("display()")
        if not self._check_access():
            return f"Ошибка: доступ запрещен для роли '{self.user_role}'"
        return f"Отображение изображения {self.filename} ({self._width}x{self._height})"
    
    def get_size(self) -> tuple[int, int]:
        """Возвращает размер"""
        # ПРОБЛЕМА 14: Дублирование всей логики в каждом методе
        self._log("get_size()")
        if not self._check_access():
            raise PermissionError(f"Доступ запрещен для роли '{self.user_role}'")
        return (self._width, self._height)
    
    def get_file_size(self) -> int:
        """Возвращает размер файла"""
        # ПРОБЛЕМА 15: Еще одно дублирование
        self._log("get_file_size()")
        if not self._check_access():
            raise PermissionError(f"Доступ запрещен для роли '{self.user_role}'")
        return self._file_size
    
    def get_access_log(self) -> list[str]:
        """Возвращает лог обращений"""
        return self._access_log.copy()


# === Демонстрация проблем ===
def main():
    print("=== Демонстрация проблем без использования Proxy ===\n")
    
    # Проблема 1: Загрузка при создании, даже если не нужна
    print("1. Проблема: загрузка при создании объекта")
    print("-" * 50)
    print("Создаем объект изображения (загрузка происходит сразу):")
    image = Image("photo.jpg")
    print("Объект создан, но изображение уже загружено, даже если мы его не используем\n")
    
    # Проблема 2: Нет кэширования
    print("2. Проблема: нет кэширования")
    print("-" * 50)
    print("Каждый раз обращаемся к данным напрямую")
    size1 = image.get_size()
    size2 = image.get_size()
    print(f"Размер: {size1}, {size2}\n")
    
    # Проблема 3: Смешивание логики
    print("3. Проблема: смешивание контроля доступа с бизнес-логикой")
    print("-" * 50)
    print("Создаем изображение с контролем доступа (загрузка происходит даже для пользователя без доступа):")
    user_image = ImageWithAccessControl("secret.jpg", "user")
    print("Попытка доступа:")
    result = user_image.display()
    print(f"Результат: {result}\n")
    
    # Проблема 4: Все смешано
    print("4. Проблема: все смешано в одном классе")
    print("-" * 50)
    print("Создаем изображение со всеми функциями (загрузка происходит сразу):")
    full_image = ImageWithEverything("document.jpg", "admin", enable_logging=True)
    print("Используем изображение:")
    full_image.get_size()
    full_image.display()


if __name__ == "__main__":
    main()


"""
Чем плох этот код:

1. Нет ленивой инициализации:
   - Ресурсы загружаются сразу при создании объекта
   - Даже если объект никогда не используется
   - Тратится время и память на ненужные операции

2. Нет кэширования:
   - Каждый раз выполняются одни и те же операции
   - Нет оптимизации повторных запросов
   - Снижение производительности

3. Смешивание ответственности:
   - Бизнес-логика смешана с логикой контроля доступа
   - Бизнес-логика смешана с логированием
   - Нарушение принципа единственной ответственности

4. Дублирование кода:
   - Проверка доступа дублируется в каждом методе
   - Логирование дублируется в каждом методе
   - Сложно поддерживать консистентность

5. Нарушение принципа открытости/закрытости:
   - Чтобы добавить новую функциональность, нужно изменять существующий класс
   - Невозможно комбинировать функциональность гибко
   - Высокий риск внесения ошибок

6. Сложность тестирования:
   - Невозможно тестировать бизнес-логику отдельно от контроля доступа
   - Невозможно тестировать без реальной загрузки ресурсов
   - Высокая связанность компонентов

7. Плохая расширяемость:
   - Сложно добавить новую функциональность (например, кэширование)
   - Нужно изменять существующий код
   - Высокий риск поломки существующей функциональности

8. Нарушение принципа разделения интерфейсов:
   - Один класс делает слишком много
   - Клиент вынужден зависеть от функциональности, которая ему не нужна
   - Сложно использовать класс в разных контекстах

9. Неэффективное использование ресурсов:
   - Ресурсы загружаются даже когда не нужны
   - Нет оптимизации доступа к ресурсам
   - Плохая производительность при работе с большими объектами

10. Сложность поддержки:
    - Сложно понять, какая логика где находится
    - Сложно изменить одну часть без влияния на другую
    - Высокий cognitive load при чтении кода

11. Отсутствие гибкости:
    - Невозможно комбинировать функциональность (например, логирование + кэширование)
    - Невозможно отключить ненужную функциональность
    - Жесткая привязка к конкретной реализации

12. Нарушение принципа инверсии зависимостей:
    - Клиент зависит от конкретной реализации
    - Невозможно заменить реализацию без изменения клиентского кода
    - Высокая связанность компонентов
"""

