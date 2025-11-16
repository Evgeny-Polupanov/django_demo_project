import functools
import logging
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

def main():
    print(get_text("ABC"))
    print(get_number(2), get_number(3.5), get_number("3"))
    some_object = SomeClass()
    some_object.greeting()
    print(adder(1, 2, 3))

if __name__ == "__main__":
    main()
