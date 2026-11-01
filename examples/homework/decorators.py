import functools
import logging
import time
from collections.abc import Callable


# =============================================================================
# 1. ПРОСТЫЕ ДЕКОРАТОРЫ БЕЗ АРГУМЕНТОВ
# =============================================================================
def lowercase(func: Callable) -> Callable:
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        if isinstance(result, str):
            return result.lower()
        return result
    return wrapper

@lowercase
def get_text(text) -> str:
    return text

# =============================================================================
# 2. ДЕКОРАТОРЫ С АРГУМЕНТАМИ (ПАРАМЕТРИЗОВАННЫЕ)
# =============================================================================
def raise_to_power_of(num: int):
    def decorator(func: Callable) -> Callable:
        def wrapper(*args, **kwargs):
            result = func(*args, **kwargs)
            if isinstance(result, int | float):
                result = pow(result, num)
            return result
        return wrapper
    return decorator

@raise_to_power_of(2)
def get_number(num: float) -> int | float:
    return num

# =============================================================================
# 3. ДЕКОРАТОРЫ КЛАССОВ
# =============================================================================
def with_greeting(cls):
    def greeting(*args, **kwargs):
        print("Hello, world!")
    cls.greeting = greeting
    return cls

@with_greeting
class SomeClass:
    def goodbye(self):
        print("Goodbye!")

# =============================================================================
# 4. ПРОДВИНУТЫЕ ДЕКОРАТОРЫ
# =============================================================================
def logged(logger_name: str | None = None):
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

@logged("logger")
def adder(a: int, b: int, c: int):
    return a + b + c

# =============================================================================
# 5. ДЕКОРАТОРЫ С СОСТОЯНИЕМ
# =============================================================================
class StatefulDecorator:
    def __init__(self, initial_state: any = None):
        self.state = initial_state
        self.call_count = 0

    def __call__(self, func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            self.call_count += 1
            print(f"Состояние декоратора: {self.state}, вызовов: {self.call_count}")

            if self.state is None:
                self.state = "Инициализирован"

            return func(*args, **kwargs)

        wrapper.get_state = lambda: self.state
        wrapper.set_state = lambda new_state: setattr(self, "state", new_state)
        wrapper.get_call_count = lambda: self.call_count

        return wrapper

@StatefulDecorator()
def multiplier(a: int, b: int, c: int):
    return a * b * c

# =============================================================================
# 6. ДЕКОРАТОРЫ ДЛЯ АСИНХРОННЫХ ФУНКЦИЙ
# =============================================================================
def async_timer(func):
    @functools.wraps(func)
    async def wrapper(*args, **kwargs):
        start_time = time.time()
        result = await func(*args, **kwargs)
        end_time = time.time()

        print(f"Асинхронная функция {func.__name__} выполнялась {end_time - start_time:.4f} секунд.")

        return result
    return wrapper

@async_timer
async def subtractor(a: int, b: int):
    return a - b

def print_str_result(func: Callable):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        result = func(*args, *kwargs)
        print(result)
    return wrapper

@print_str_result
def get_value():
    return 3.14

def main():
    print(get_text("ABC"))
    print(get_number(2), get_number(3.5), get_number("3"))
    some_object = SomeClass()
    some_object.greeting()
    print(adder(1, 2, 3))
    print(multiplier(1, 2, 3))
    get_value()

if __name__ == "__main__":
    main()
