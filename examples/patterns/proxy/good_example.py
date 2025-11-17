from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Optional
import time
import os


# === Интерфейс для работы с изображениями ===
class Image(ABC):
    """Абстрактный интерфейс для работы с изображениями"""
    
    @abstractmethod
    def display(self) -> str:
        """Отображает изображение"""
        pass
    
    @abstractmethod
    def get_size(self) -> tuple[int, int]:
        """Возвращает размер изображения (ширина, высота)"""
        pass
    
    @abstractmethod
    def get_file_size(self) -> int:
        """Возвращает размер файла в байтах"""
        pass


# === Реальный объект - тяжелое изображение ===
class RealImage(Image):
    """Реальное изображение, которое дорого загружать"""
    
    def __init__(self, filename: str):
        self.filename = filename
        self._width: Optional[int] = None
        self._height: Optional[int] = None
        self._file_size: Optional[int] = None
        self._loaded = False
        print(f"[RealImage] Создан объект для {filename}, но изображение еще не загружено")
    
    def _load_from_disk(self) -> None:
        """Имитация загрузки изображения с диска (дорогая операция)"""
        if self._loaded:
            return
        
        print(f"[RealImage] Загрузка изображения {self.filename} с диска...")
        time.sleep(0.5)  # Имитация медленной загрузки
        
        # Имитация получения метаданных
        self._width = 1920
        self._height = 1080
        self._file_size = 2_500_000  # 2.5 MB
        
        self._loaded = True
        print(f"[RealImage] Изображение {self.filename} загружено")
    
    def display(self) -> str:
        """Отображает изображение"""
        self._load_from_disk()
        return f"Отображение изображения {self.filename} ({self._width}x{self._height})"
    
    def get_size(self) -> tuple[int, int]:
        """Возвращает размер изображения"""
        self._load_from_disk()
        return (self._width, self._height)
    
    def get_file_size(self) -> int:
        """Возвращает размер файла"""
        self._load_from_disk()
        return self._file_size


# === Прокси для ленивой загрузки и кэширования ===
class ImageProxy(Image):
    """Прокси для изображения с ленивой загрузкой и кэшированием"""
    
    def __init__(self, filename: str):
        self.filename = filename
        self._real_image: Optional[RealImage] = None
        self._cached_size: Optional[tuple[int, int]] = None
        self._cached_file_size: Optional[int] = None
        print(f"[ImageProxy] Создан прокси для {filename}")
    
    def _get_real_image(self) -> RealImage:
        """Получает реальное изображение (ленивая инициализация)"""
        if self._real_image is None:
            self._real_image = RealImage(self.filename)
        return self._real_image
    
    def display(self) -> str:
        """Отображает изображение (ленивая загрузка)"""
        print(f"[ImageProxy] Запрос на отображение {self.filename}")
        return self._get_real_image().display()
    
    def get_size(self) -> tuple[int, int]:
        """Возвращает размер изображения (с кэшированием)"""
        if self._cached_size is None:
            print(f"[ImageProxy] Получение размера {self.filename} (кэш пуст)")
            self._cached_size = self._get_real_image().get_size()
        else:
            print(f"[ImageProxy] Получение размера {self.filename} (из кэша)")
        return self._cached_size
    
    def get_file_size(self) -> int:
        """Возвращает размер файла (с кэшированием)"""
        if self._cached_file_size is None:
            print(f"[ImageProxy] Получение размера файла {self.filename} (кэш пуст)")
            self._cached_file_size = self._get_real_image().get_file_size()
        else:
            print(f"[ImageProxy] Получение размера файла {self.filename} (из кэша)")
        return self._cached_file_size


# === Защитный прокси с контролем доступа ===
class ProtectedImageProxy(Image):
    """Прокси с контролем доступа к изображению"""
    
    def __init__(self, filename: str, user_role: str):
        self.filename = filename
        self.user_role = user_role
        self._real_image: Optional[RealImage] = None
        print(f"[ProtectedImageProxy] Создан защищенный прокси для {filename}, роль: {user_role}")
    
    def _check_access(self) -> bool:
        """Проверяет доступ пользователя"""
        # Только администраторы могут просматривать изображения
        return self.user_role == "admin"
    
    def _get_real_image(self) -> RealImage:
        """Получает реальное изображение"""
        if self._real_image is None:
            self._real_image = RealImage(self.filename)
        return self._real_image
    
    def display(self) -> str:
        """Отображает изображение с проверкой доступа"""
        if not self._check_access():
            return f"Ошибка: доступ запрещен для роли '{self.user_role}'"
        print(f"[ProtectedImageProxy] Доступ разрешен для {self.filename}")
        return self._get_real_image().display()
    
    def get_size(self) -> tuple[int, int]:
        """Возвращает размер изображения с проверкой доступа"""
        if not self._check_access():
            raise PermissionError(f"Доступ запрещен для роли '{self.user_role}'")
        return self._get_real_image().get_size()
    
    def get_file_size(self) -> int:
        """Возвращает размер файла с проверкой доступа"""
        if not self._check_access():
            raise PermissionError(f"Доступ запрещен для роли '{self.user_role}'")
        return self._get_real_image().get_file_size()


# === Логирующий прокси ===
class LoggingImageProxy(Image):
    """Прокси с логированием всех обращений"""
    
    def __init__(self, filename: str, image: Image):
        self.filename = filename
        self._image = image
        self._access_log: list[str] = []
        print(f"[LoggingImageProxy] Создан логирующий прокси для {filename}")
    
    def _log(self, operation: str) -> None:
        """Логирует операцию"""
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {operation} для {self.filename}"
        self._access_log.append(log_entry)
        print(log_entry)
    
    def display(self) -> str:
        """Отображает изображение с логированием"""
        self._log("display()")
        return self._image.display()
    
    def get_size(self) -> tuple[int, int]:
        """Возвращает размер с логированием"""
        self._log("get_size()")
        return self._image.get_size()
    
    def get_file_size(self) -> int:
        """Возвращает размер файла с логированием"""
        self._log("get_file_size()")
        return self._image.get_file_size()
    
    def get_access_log(self) -> list[str]:
        """Возвращает лог обращений"""
        return self._access_log.copy()


# === Демонстрация использования ===
def main():
    print("=== Демонстрация паттерна Proxy ===\n")
    
    # 1. Ленивая загрузка с прокси
    print("1. Ленивая загрузка изображения:")
    print("-" * 50)
    image_proxy = ImageProxy("photo.jpg")
    
    # Изображение еще не загружено
    print("\nПолучение размера (первый раз - загрузка):")
    size = image_proxy.get_size()
    print(f"Размер: {size[0]}x{size[1]}\n")
    
    print("Получение размера (второй раз - из кэша):")
    size = image_proxy.get_size()
    print(f"Размер: {size[0]}x{size[1]}\n")
    
    print("Отображение изображения (загрузка):")
    result = image_proxy.display()
    print(f"Результат: {result}\n")
    
    # 2. Защитный прокси
    print("\n2. Защитный прокси с контролем доступа:")
    print("-" * 50)
    admin_proxy = ProtectedImageProxy("secret.jpg", "admin")
    user_proxy = ProtectedImageProxy("secret.jpg", "user")
    
    print("\nПопытка администратора:")
    result = admin_proxy.display()
    print(f"Результат: {result}\n")
    
    print("Попытка обычного пользователя:")
    result = user_proxy.display()
    print(f"Результат: {result}\n")
    
    # 3. Логирующий прокси
    print("\n3. Логирующий прокси:")
    print("-" * 50)
    real_image = RealImage("document.jpg")
    logging_proxy = LoggingImageProxy("document.jpg", real_image)
    
    logging_proxy.get_size()
    logging_proxy.get_file_size()
    logging_proxy.display()
    
    print("\nЛог обращений:")
    for entry in logging_proxy.get_access_log():
        print(f"  {entry}")


if __name__ == "__main__":
    main()


"""
Плюсы реализации с паттерном Proxy:

1. Ленивая инициализация:
   - Ресурсы загружаются только когда они действительно нужны
   - Экономия памяти и времени при старте приложения
   - Улучшение производительности при работе с большими объектами

2. Кэширование:
   - Результаты дорогих операций сохраняются
   - Повторные запросы выполняются быстрее
   - Снижение нагрузки на систему

3. Контроль доступа:
   - Легко добавить проверку прав доступа
   - Безопасность на уровне архитектуры
   - Централизованное управление доступом

4. Логирование и мониторинг:
   - Легко добавить логирование всех обращений
   - Отслеживание использования ресурсов
   - Аудит доступа к объектам

5. Разделение ответственности:
   - Реальный объект отвечает только за свою функциональность
   - Прокси отвечает за дополнительную логику
   - Соблюдение принципа единственной ответственности

6. Прозрачность для клиента:
   - Клиентский код не знает о существовании прокси
   - Прокси имеет тот же интерфейс, что и реальный объект
   - Легко заменить реальный объект на прокси и наоборот

7. Гибкость:
   - Можно комбинировать несколько прокси (например, логирующий + защитный)
   - Легко добавить новую функциональность через новый прокси
   - Не нужно изменять исходный объект

8. Производительность:
   - Оптимизация доступа к ресурсам
   - Снижение количества обращений к дорогим операциям
   - Улучшение отзывчивости приложения

9. Соблюдение SOLID принципов:
   - Single Responsibility: каждый прокси отвечает за одну задачу
   - Open/Closed: можно добавлять новые прокси без изменения существующих
   - Liskov Substitution: прокси может заменить реальный объект
   - Dependency Inversion: клиент зависит от абстракции, а не от реализации

10. Управление ресурсами:
    - Контроль жизненного цикла объектов
    - Оптимизация использования памяти
    - Управление соединениями и ресурсами
"""

