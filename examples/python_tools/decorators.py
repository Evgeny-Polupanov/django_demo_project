"""
Примеры декораторов в Python для изучения

Этот файл содержит различные примеры декораторов, от простых до продвинутых,
для демонстрации концепций декораторов в Python.
"""

import functools
import time
import logging
from typing import Callable, Any, Optional
from datetime import datetime


# =============================================================================
# 1. ПРОСТЫЕ ДЕКОРАТОРЫ БЕЗ АРГУМЕНТОВ
# =============================================================================

def simple_timer(func: Callable) -> Callable:
    """
    Простой декоратор для измерения времени выполнения функции.
    """
    def wrapper(*args, **kwargs):
        start_time = time.time()
        result = func(*args, **kwargs)
        end_time = time.time()
        print(f"Функция {func.__name__} выполнялась {end_time - start_time:.4f} секунд")
        return result
    return wrapper


def uppercase_result(func: Callable) -> Callable:
    """
    Декоратор, который преобразует результат функции в верхний регистр.
    """
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        if isinstance(result, str):
            return result.upper()
        return result
    return wrapper


def call_counter(func: Callable) -> Callable:
    """
    Декоратор для подсчета количества вызовов функции.
    """
    def wrapper(*args, **kwargs):
        wrapper.count += 1
        print(f"Функция {func.__name__} вызвана {wrapper.count} раз(а)")
        return func(*args, **kwargs)
    wrapper.count = 0
    return wrapper


# =============================================================================
# 2. ДЕКОРАТОРЫ С АРГУМЕНТАМИ (ПАРАМЕТРИЗОВАННЫЕ)
# =============================================================================

def repeat(times: int):
    """
    Декоратор с аргументами для повторного выполнения функции.
    """
    def decorator(func: Callable) -> Callable:
        def wrapper(*args, **kwargs):
            results = []
            for i in range(times):
                print(f"Выполнение {i + 1}/{times}")
                result = func(*args, **kwargs)
                results.append(result)
            return results
        return wrapper
    return decorator


def retry(max_attempts: int = 3, delay: float = 1.0):
    """
    Декоратор для повторных попыток выполнения функции при ошибках.
    """
    def decorator(func: Callable) -> Callable:
        def wrapper(*args, **kwargs):
            last_exception = None
            
            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    if attempt < max_attempts - 1:
                        print(f"Попытка {attempt + 1} неудачна: {e}. Повтор через {delay} сек...")
                        time.sleep(delay)
                    else:
                        print(f"Все {max_attempts} попыток неудачны")
            
            raise last_exception
        return wrapper
    return decorator


def validate_types(**expected_types):
    """
    Декоратор для валидации типов аргументов функции.
    """
    def decorator(func: Callable) -> Callable:
        def wrapper(*args, **kwargs):
            # Получаем имена аргументов функции
            import inspect
            sig = inspect.signature(func)
            bound_args = sig.bind(*args, **kwargs)
            bound_args.apply_defaults()
            
            # Проверяем типы
            for param_name, expected_type in expected_types.items():
                if param_name in bound_args.arguments:
                    value = bound_args.arguments[param_name]
                    if not isinstance(value, expected_type):
                        raise TypeError(
                            f"Аргумент '{param_name}' должен быть типа {expected_type.__name__}, "
                            f"получен {type(value).__name__}"
                        )
            
            return func(*args, **kwargs)
        return wrapper
    return decorator


# =============================================================================
# 3. ДЕКОРАТОРЫ КЛАССОВ
# =============================================================================

def singleton(cls):
    """
    Декоратор класса для реализации паттерна Singleton.
    """
    instances = {}
    
    def get_instance(*args, **kwargs):
        if cls not in instances:
            instances[cls] = cls(*args, **kwargs)
        return instances[cls]
    
    return get_instance


def add_methods(**methods):
    """
    Декоратор класса для добавления методов к классу.
    """
    def decorator(cls):
        for method_name, method_func in methods.items():
            setattr(cls, method_name, method_func)
        return cls
    return decorator


def auto_property(cls):
    """
    Декоратор класса для автоматического создания свойств из приватных атрибутов.
    """
    for name in dir(cls):
        if name.startswith('_') and not name.startswith('__'):
            prop_name = name[1:]  # убираем подчеркивание
            
            def make_property(attr_name):
                def getter(self):
                    return getattr(self, attr_name)
                
                def setter(self, value):
                    setattr(self, attr_name, value)
                
                return property(getter, setter)
            
            setattr(cls, prop_name, make_property(name))
    
    return cls


# =============================================================================
# 4. ПРОДВИНУТЫЕ ДЕКОРАТОРЫ
# =============================================================================

def logged(logger_name: str = None):
    """
    Декоратор с использованием functools.wraps для логирования.
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            logger = logging.getLogger(logger_name or func.__module__)
            
            logger.info(f"Вызов функции {func.__name__} с аргументами: {args}, {kwargs}")
            
            try:
                result = func(*args, **kwargs)
                logger.info(f"Функция {func.__name__} успешно завершена")
                return result
            except Exception as e:
                logger.error(f"Ошибка в функции {func.__name__}: {e}")
                raise
        
        return wrapper
    return decorator


def cache_result(func: Callable) -> Callable:
    """
    Декоратор для кэширования результатов функции.
    """
    cache = {}
    
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        # Создаем ключ кэша из аргументов
        cache_key = str(args) + str(sorted(kwargs.items()))
        
        if cache_key in cache:
            print(f"Результат для {func.__name__} взят из кэша")
            return cache[cache_key]
        
        result = func(*args, **kwargs)
        cache[cache_key] = result
        print(f"Результат для {func.__name__} сохранен в кэш")
        return result
    
    # Добавляем методы для управления кэшем
    wrapper.cache_clear = lambda: cache.clear()
    wrapper.cache_info = lambda: f"Кэш содержит {len(cache)} элементов"
    
    return wrapper


def rate_limit(calls_per_minute: int = 60):
    """
    Декоратор для ограничения частоты вызовов функции.
    """
    def decorator(func: Callable) -> Callable:
        calls = []
        
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            now = time.time()
            
            # Удаляем вызовы старше минуты
            calls[:] = [call_time for call_time in calls if now - call_time < 60]
            
            if len(calls) >= calls_per_minute:
                raise Exception(f"Превышен лимит вызовов: {calls_per_minute} в минуту")
            
            calls.append(now)
            return func(*args, **kwargs)
        
        return wrapper
    return decorator


# =============================================================================
# 5. ДЕКОРАТОРЫ С СОСТОЯНИЕМ
# =============================================================================

class StatefulDecorator:
    """
    Декоратор с состоянием в виде класса.
    """
    def __init__(self, initial_state: Any = None):
        self.state = initial_state
        self.call_count = 0
    
    def __call__(self, func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            self.call_count += 1
            print(f"Состояние декоратора: {self.state}, вызовов: {self.call_count}")
            
            # Можем изменять состояние
            if self.state is None:
                self.state = "инициализирован"
            
            return func(*args, **kwargs)
        
        # Добавляем методы для управления состоянием
        wrapper.get_state = lambda: self.state
        wrapper.set_state = lambda new_state: setattr(self, 'state', new_state)
        wrapper.get_call_count = lambda: self.call_count
        
        return wrapper


# =============================================================================
# 6. ДЕКОРАТОРЫ ДЛЯ АСИНХРОННЫХ ФУНКЦИЙ
# =============================================================================

def async_timer(func):
    """
    Декоратор для измерения времени выполнения асинхронных функций.
    """
    @functools.wraps(func)
    async def wrapper(*args, **kwargs):
        start_time = time.time()
        result = await func(*args, **kwargs)
        end_time = time.time()
        print(f"Асинхронная функция {func.__name__} выполнялась {end_time - start_time:.4f} секунд")
        return result
    return wrapper


# =============================================================================
# 7. ПРИМЕРЫ ИСПОЛЬЗОВАНИЯ
# =============================================================================

if __name__ == "__main__":
    print("=== Примеры использования декораторов ===\n")
    
    # Простые декораторы
    @simple_timer
    def slow_function():
        time.sleep(0.1)
        return "Готово!"
    
    @uppercase_result
    def greet(name):
        return f"Привет, {name}!"
    
    @call_counter
    def add(a, b):
        return a + b
    
    print("1. Простые декораторы:")
    print(slow_function())
    print(greet("мир"))
    print(add(2, 3))
    print(add(5, 7))
    print()
    
    # Декораторы с аргументами
    @repeat(3)
    def say_hello():
        return "Привет!"
    
    @retry(max_attempts=2, delay=0.1)
    def unreliable_function():
        import random
        if random.random() < 0.7:
            raise Exception("Случайная ошибка")
        return "Успех!"
    
    @validate_types(name=str, age=int)
    def create_person(name, age):
        return f"Человек: {name}, возраст: {age}"
    
    print("2. Декораторы с аргументами:")
    print(say_hello())
    try:
        print(unreliable_function())
    except Exception as e:
        print(f"Ошибка: {e}")
    print(create_person("Анна", 25))
    print()
    
    # Декораторы классов
    @singleton
    class DatabaseConnection:
        def __init__(self):
            self.connected = True
            print("Создано подключение к базе данных")
    
    @add_methods(
        get_info=lambda self: f"Информация о {self.name}",
        is_active=lambda self: True
    )
    class User:
        def __init__(self, name):
            self.name = name
    
    @auto_property
    class Person:
        def __init__(self, name, age):
            self._name = name
            self._age = age
    
    print("3. Декораторы классов:")
    db1 = DatabaseConnection()
    db2 = DatabaseConnection()
    print(f"Один и тот же объект: {db1 is db2}")
    
    user = User("Иван")
    print(user.get_info())
    print(user.is_active())
    
    person = Person("Мария", 30)
    print(f"Имя: {person.name}, Возраст: {person.age}")
    person.name = "Елена"
    print(f"Новое имя: {person.name}")
    print()
    
    # Продвинутые декораторы
    @cache_result
    def expensive_calculation(n):
        time.sleep(0.1)  # Имитация долгих вычислений
        return n * n
    
    @rate_limit(calls_per_minute=2)
    def limited_function():
        return "Вызов разрешен"
    
    print("4. Продвинутые декораторы:")
    print(expensive_calculation(5))
    print(expensive_calculation(5))  # Из кэша
    print(expensive_calculation.cache_info())
    
    print(limited_function())
    print(limited_function())
    try:
        print(limited_function())  # Превышен лимит
    except Exception as e:
        print(f"Ошибка: {e}")
    print()
    
    # Декораторы с состоянием
    @StatefulDecorator("начальное состояние")
    def stateful_function():
        return "Выполнено"
    
    print("5. Декораторы с состоянием:")
    print(stateful_function())
    print(f"Состояние: {stateful_function.get_state()}")
    print(f"Количество вызовов: {stateful_function.get_call_count()}")
    stateful_function.set_state("новое состояние")
    print(stateful_function())
    print(f"Новое состояние: {stateful_function.get_state()}")
    print()
    
    print("=== Все примеры выполнены! ===")
