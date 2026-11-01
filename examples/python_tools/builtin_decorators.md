# Встроенные декораторы Python

Этот документ содержит описание самых полезных встроенных декораторов Python, которые доступны в стандартной библиотеке.

## 1. functools.wraps

**Назначение:** Сохраняет метаданные оригинальной функции при использовании декораторов.

**Проблема без wraps:**
```python
def my_decorator(func):
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)
    return wrapper

@my_decorator
def my_function():
    """Документация функции"""
    pass

print(my_function.__name__)  # 'wrapper' вместо 'my_function'
print(my_function.__doc__)  # None вместо документации
```

**Решение с wraps:**
```python
from functools import wraps

def my_decorator(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)
    return wrapper

@my_decorator
def my_function():
    """Документация функции"""
    pass

print(my_function.__name__)  # 'my_function'
print(my_function.__doc__)  # 'Документация функции'
```

## 2. functools.lru_cache

**Назначение:** Кэширует результаты функции с ограничением по размеру кэша (Least Recently Used).

```python
from functools import lru_cache

@lru_cache(maxsize=128)
def fibonacci(n):
    if n < 2:
        return n
    return fibonacci(n-1) + fibonacci(n-2)

# Первый вызов - вычисляется
print(fibonacci(10))  # 55

# Повторный вызов - берется из кэша
print(fibonacci(10))  # 55 (из кэша)

# Информация о кэше
print(fibonacci.cache_info())  # CacheInfo(hits=9, misses=11, maxsize=128, currsize=11)

# Очистка кэша
fibonacci.cache_clear()
```

## 3. functools.cached_property

**Назначение:** Создает кэшированное свойство класса, которое вычисляется только один раз.

```python
from functools import cached_property

class Circle:
    def __init__(self, radius):
        self.radius = radius
    
    @cached_property
    def area(self):
        print("Вычисляем площадь...")
        return 3.14159 * self.radius ** 2

circle = Circle(5)
print(circle.area)  # Вычисляем площадь... 78.53975
print(circle.area)  # 78.53975 (из кэша, без повторного вычисления)
```

## 4. functools.singledispatch

**Назначение:** Создает перегруженные функции на основе типа первого аргумента.

```python
from functools import singledispatch

@singledispatch
def process_data(data):
    return f"Обработка неизвестного типа: {type(data)}"

@process_data.register
def _(data: str):
    return f"Обработка строки: {data.upper()}"

@process_data.register
def _(data: int):
    return f"Обработка числа: {data * 2}"

@process_data.register
def _(data: list):
    return f"Обработка списка: {len(data)} элементов"

print(process_data("hello"))     # Обработка строки: HELLO
print(process_data(42))          # Обработка числа: 84
print(process_data([1, 2, 3]))   # Обработка списка: 3 элементов
print(process_data(3.14))        # Обработка неизвестного типа: <class 'float'>
```

## 5. functools.total_ordering

**Назначение:** Автоматически генерирует методы сравнения на основе `__eq__` и одного из методов сравнения.

```python
from functools import total_ordering

@total_ordering
class Person:
    def __init__(self, name, age):
        self.name = name
        self.age = age
    
    def __eq__(self, other):
        return self.age == other.age
    
    def __lt__(self, other):
        return self.age < other.age

person1 = Person("Анна", 25)
person2 = Person("Иван", 30)

print(person1 < person2)   # True
print(person1 <= person2)  # True
print(person1 > person2)   # False
print(person1 >= person2)  # False
print(person1 == person2)  # False
print(person1 != person2)  # True
```

## 6. property

**Назначение:** Создает свойства класса с геттерами, сеттерами и делитерами.

```python
class Temperature:
    def __init__(self, celsius=0):
        self._celsius = celsius
    
    @property
    def celsius(self):
        return self._celsius
    
    @celsius.setter
    def celsius(self, value):
        if value < -273.15:
            raise ValueError("Температура не может быть ниже абсолютного нуля")
        self._celsius = value
    
    @property
    def fahrenheit(self):
        return self._celsius * 9/5 + 32
    
    @fahrenheit.setter
    def fahrenheit(self, value):
        self.celsius = (value - 32) * 5/9

temp = Temperature(25)
print(f"{temp.celsius}°C = {temp.fahrenheit}°F")  # 25°C = 77.0°F

temp.fahrenheit = 100
print(f"{temp.celsius}°C = {temp.fahrenheit}°F")  # 37.77777777777778°C = 100.0°F
```

## 7. staticmethod

**Назначение:** Создает статические методы класса, которые не требуют экземпляра класса.

```python
class MathUtils:
    @staticmethod
    def add(a, b):
        return a + b
    
    @staticmethod
    def multiply(a, b):
        return a * b
    
    @staticmethod
    def is_even(number):
        return number % 2 == 0

# Вызов без создания экземпляра класса
print(MathUtils.add(5, 3))        # 8
print(MathUtils.multiply(4, 6))    # 24
print(MathUtils.is_even(10))       # True

# Также можно вызывать через экземпляр
math = MathUtils()
print(math.add(2, 3))              # 5
```

## 8. classmethod

**Назначение:** Создает методы класса, которые получают класс как первый аргумент.

```python
class Person:
    population = 0
    
    def __init__(self, name, age):
        self.name = name
        self.age = age
        Person.population += 1
    
    @classmethod
    def from_birth_year(cls, name, birth_year):
        """Альтернативный конструктор"""
        age = 2024 - birth_year
        return cls(name, age)
    
    @classmethod
    def get_population(cls):
        """Получить количество созданных экземпляров"""
        return cls.population
    
    def __str__(self):
        return f"{self.name}, {self.age} лет"

# Обычный конструктор
person1 = Person("Анна", 25)

# Альтернативный конструктор
person2 = Person.from_birth_year("Иван", 1990)

print(person1)                    # Анна, 25 лет
print(person2)                    # Иван, 34 лет
print(Person.get_population())    # 2
```

## 9. abstractmethod (abc)

**Назначение:** Создает абстрактные методы, которые должны быть реализованы в подклассах.

```python
from abc import ABC, abstractmethod

class Shape(ABC):
    @abstractmethod
    def area(self):
        pass
    
    @abstractmethod
    def perimeter(self):
        pass
    
    def description(self):
        return f"Фигура с площадью {self.area()} и периметром {self.perimeter()}"

class Rectangle(Shape):
    def __init__(self, width, height):
        self.width = width
        self.height = height
    
    def area(self):
        return self.width * self.height
    
    def perimeter(self):
        return 2 * (self.width + self.height)

class Circle(Shape):
    def __init__(self, radius):
        self.radius = radius
    
    def area(self):
        return 3.14159 * self.radius ** 2
    
    def perimeter(self):
        return 2 * 3.14159 * self.radius

# Нельзя создать экземпляр абстрактного класса
# shape = Shape()  # TypeError: Can't instantiate abstract class Shape

# Можно создать экземпляры конкретных классов
rect = Rectangle(5, 3)
circle = Circle(4)

print(rect.description())    # Фигура с площадью 15 и периметром 16
print(circle.description())  # Фигура с площадью 50.26544 и периметром 25.13272
```

## 10. dataclass (dataclasses)

**Назначение:** Автоматически генерирует специальные методы для классов данных.

```python
from dataclasses import dataclass, field
from typing import List

@dataclass
class Person:
    name: str
    age: int
    email: str = ""  # Значение по умолчанию
    hobbies: List[str] = field(default_factory=list)  # Мутабельное значение по умолчанию
    
    def __post_init__(self):
        """Выполняется после инициализации"""
        if self.age < 0:
            raise ValueError("Возраст не может быть отрицательным")

# Автоматически генерируются __init__, __repr__, __eq__
person1 = Person("Анна", 25, "anna@example.com", ["чтение", "спорт"])
person2 = Person("Иван", 30, "ivan@example.com")

print(person1)  # Person(name='Анна', age=25, email='anna@example.com', hobbies=['чтение', 'спорт'])
print(person1 == person2)  # False

# Можно заморозить экземпляр
@dataclass(frozen=True)
class Point:
    x: int
    y: int

point = Point(1, 2)
# point.x = 3  # FrozenInstanceError: cannot assign to field 'x'
```

## 11. contextmanager (contextlib)

**Назначение:** Создает контекстные менеджеры из генераторных функций.

```python
from contextlib import contextmanager
import time

@contextmanager
def timer():
    """Контекстный менеджер для измерения времени"""
    start = time.time()
    try:
        yield
    finally:
        end = time.time()
        print(f"Время выполнения: {end - start:.4f} секунд")

@contextmanager
def file_manager(filename, mode):
    """Контекстный менеджер для работы с файлами"""
    file = open(filename, mode)
    try:
        yield file
    finally:
        file.close()

# Использование
with timer():
    time.sleep(0.1)
    print("Выполняется какая-то операция...")

# Вывод:
# Выполняется какая-то операция...
# Время выполнения: 0.1001 секунд
```

## 12. wraps (functools) - расширенный пример

**Назначение:** Продвинутое использование wraps с сохранением сигнатуры функции.

```python
from functools import wraps
import inspect

def debug_calls(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        sig = inspect.signature(func)
        bound_args = sig.bind(*args, **kwargs)
        bound_args.apply_defaults()
        
        print(f"Вызов {func.__name__} с аргументами:")
        for name, value in bound_args.arguments.items():
            print(f"  {name} = {value}")
        
        result = func(*args, **kwargs)
        print(f"Результат: {result}")
        return result
    
    return wrapper

@debug_calls
def calculate(a, b, operation="add"):
    if operation == "add":
        return a + b
    elif operation == "multiply":
        return a * b
    else:
        return 0

calculate(5, 3, operation="multiply")
# Вывод:
# Вызов calculate с аргументами:
#   a = 5
#   b = 3
#   operation = multiply
# Результат: 15
```

## Заключение

Эти встроенные декораторы Python покрывают большинство распространенных задач:

- **functools.wraps** - для сохранения метаданных функций
- **functools.lru_cache** - для кэширования результатов
- **functools.cached_property** - для кэшированных свойств
- **functools.singledispatch** - для перегрузки функций
- **functools.total_ordering** - для автоматических методов сравнения
- **property** - для создания свойств класса
- **staticmethod** - для статических методов
- **classmethod** - для методов класса
- **abstractmethod** - для абстрактных методов
- **dataclass** - для классов данных
- **contextmanager** - для контекстных менеджеров

Изучение и правильное использование этих декораторов значительно улучшит качество и читаемость вашего Python кода.
