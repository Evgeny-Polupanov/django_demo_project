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


def main():
    print(get_text("ABC"))
    print(get_number(2), get_number(3.5), get_number("3"))
    some_object = SomeClass()
    some_object.greeting()

if __name__ == "__main__":
    main()
