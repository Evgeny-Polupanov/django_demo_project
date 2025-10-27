from __future__ import annotations
from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
from dataclasses import dataclass
from enum import Enum
import math


class ColorType(Enum):
    """Типы цветов"""
    RED = "red"
    BLUE = "blue"
    GREEN = "green"
    YELLOW = "yellow"


class ShapeType(Enum):
    """Типы фигур"""
    CIRCLE = "circle"
    SQUARE = "square"
    TRIANGLE = "triangle"
    RECTANGLE = "rectangle"


@dataclass
class Point:
    """Точка в пространстве"""
    x: float
    y: float


@dataclass
class Size:
    """Размер объекта"""
    width: float
    height: float


class Color(ABC):
    """Абстрактный класс цвета - реализация в паттерне Мост"""
    
    @abstractmethod
    def get_color_name(self) -> str:
        """Возвращает название цвета"""
        pass
    
    @abstractmethod
    def get_color_code(self) -> str:
        """Возвращает код цвета"""
        pass
    
    @abstractmethod
    def get_rgb_values(self) -> tuple[int, int, int]:
        """Возвращает RGB значения цвета"""
        pass
    
    @abstractmethod
    def apply_color(self, shape_name: str) -> str:
        """Применяет цвет к фигуре"""
        pass


class RedColor(Color):
    """Красный цвет"""
    
    def get_color_name(self) -> str:
        return "Красный"
    
    def get_color_code(self) -> str:
        return "#FF0000"
    
    def get_rgb_values(self) -> tuple[int, int, int]:
        return (255, 0, 0)
    
    def apply_color(self, shape_name: str) -> str:
        return f"Красная {shape_name}"


class BlueColor(Color):
    """Синий цвет"""
    
    def get_color_name(self) -> str:
        return "Синий"
    
    def get_color_code(self) -> str:
        return "#0000FF"
    
    def get_rgb_values(self) -> tuple[int, int, int]:
        return (0, 0, 255)
    
    def apply_color(self, shape_name: str) -> str:
        return f"Синяя {shape_name}"


class GreenColor(Color):
    """Зеленый цвет"""
    
    def get_color_name(self) -> str:
        return "Зеленый"
    
    def get_color_code(self) -> str:
        return "#00FF00"
    
    def get_rgb_values(self) -> tuple[int, int, int]:
        return (0, 255, 0)
    
    def apply_color(self, shape_name: str) -> str:
        return f"Зеленая {shape_name}"


class YellowColor(Color):
    """Желтый цвет"""
    
    def get_color_name(self) -> str:
        return "Желтый"
    
    def get_color_code(self) -> str:
        return "#FFFF00"
    
    def get_rgb_values(self) -> tuple[int, int, int]:
        return (255, 255, 0)
    
    def apply_color(self, shape_name: str) -> str:
        return f"Желтая {shape_name}"


class Shape(ABC):
    """Абстрактный класс фигуры - абстракция в паттерне Мост"""
    
    def __init__(self, color: Color, position: Point):
        self.color = color
        self.position = position
        self.shape_type = self._get_shape_type()
        print(f"[Shape]: Создана {self.color.apply_color(self.shape_type)} в позиции ({position.x}, {position.y})")
    
    @abstractmethod
    def _get_shape_type(self) -> str:
        """Возвращает тип фигуры"""
        pass
    
    @abstractmethod
    def calculate_area(self) -> float:
        """Вычисляет площадь фигуры"""
        pass
    
    @abstractmethod
    def calculate_perimeter(self) -> float:
        """Вычисляет периметр фигуры"""
        pass
    
    @abstractmethod
    def get_dimensions(self) -> Size:
        """Возвращает размеры фигуры"""
        pass
    
    def draw(self) -> str:
        """Рисует фигуру"""
        color_name = self.color.get_color_name()
        shape_name = self.shape_type
        area = self.calculate_area()
        perimeter = self.calculate_perimeter()
        
        return f"Рисую {color_name.lower()} {shape_name} в позиции ({self.position.x}, {self.position.y}) с площадью {area:.2f} и периметром {perimeter:.2f}"
    
    def change_color(self, new_color: Color) -> None:
        """Изменяет цвет фигуры"""
        old_color = self.color.get_color_name()
        self.color = new_color
        new_color_name = new_color.get_color_name()
        print(f"[Shape]: Цвет {self.shape_type} изменен с {old_color.lower()} на {new_color_name.lower()}")
    
    def move(self, new_position: Point) -> None:
        """Перемещает фигуру"""
        old_pos = f"({self.position.x}, {self.position.y})"
        self.position = new_position
        new_pos = f"({new_position.x}, {new_position.y})"
        print(f"[Shape]: {self.shape_type} перемещена с позиции {old_pos} на позицию {new_pos}")
    
    def get_info(self) -> Dict[str, Any]:
        """Возвращает информацию о фигуре"""
        dimensions = self.get_dimensions()
        return {
            "type": self.shape_type,
            "color": self.color.get_color_name(),
            "color_code": self.color.get_color_code(),
            "position": {"x": self.position.x, "y": self.position.y},
            "area": self.calculate_area(),
            "perimeter": self.calculate_perimeter(),
            "dimensions": {"width": dimensions.width, "height": dimensions.height}
        }


class Circle(Shape):
    """Круг"""
    
    def __init__(self, color: Color, position: Point, radius: float):
        self.radius = radius
        super().__init__(color, position)
    
    def _get_shape_type(self) -> str:
        return "круг"
    
    def calculate_area(self) -> float:
        return math.pi * self.radius ** 2
    
    def calculate_perimeter(self) -> float:
        return 2 * math.pi * self.radius
    
    def get_dimensions(self) -> Size:
        diameter = 2 * self.radius
        return Size(width=diameter, height=diameter)
    
    def get_radius(self) -> float:
        """Возвращает радиус круга"""
        return self.radius


class Square(Shape):
    """Квадрат"""
    
    def __init__(self, color: Color, position: Point, side_length: float):
        self.side_length = side_length
        super().__init__(color, position)
    
    def _get_shape_type(self) -> str:
        return "квадрат"
    
    def calculate_area(self) -> float:
        return self.side_length ** 2
    
    def calculate_perimeter(self) -> float:
        return 4 * self.side_length
    
    def get_dimensions(self) -> Size:
        return Size(width=self.side_length, height=self.side_length)
    
    def get_side_length(self) -> float:
        """Возвращает длину стороны квадрата"""
        return self.side_length


class Triangle(Shape):
    """Треугольник"""
    
    def __init__(self, color: Color, position: Point, base: float, height: float):
        self.base = base
        self.height = height
        super().__init__(color, position)
    
    def _get_shape_type(self) -> str:
        return "треугольник"
    
    def calculate_area(self) -> float:
        return 0.5 * self.base * self.height
    
    def calculate_perimeter(self) -> float:
        # Для простоты считаем равнобедренный треугольник
        side = math.sqrt((self.base / 2) ** 2 + self.height ** 2)
        return self.base + 2 * side
    
    def get_dimensions(self) -> Size:
        return Size(width=self.base, height=self.height)
    
    def get_base_height(self) -> tuple[float, float]:
        """Возвращает основание и высоту треугольника"""
        return self.base, self.height


class Rectangle(Shape):
    """Прямоугольник"""
    
    def __init__(self, color: Color, position: Point, width: float, height: float):
        self.width = width
        self.height = height
        super().__init__(color, position)
    
    def _get_shape_type(self) -> str:
        return "прямоугольник"
    
    def calculate_area(self) -> float:
        return self.width * self.height
    
    def calculate_perimeter(self) -> float:
        return 2 * (self.width + self.height)
    
    def get_dimensions(self) -> Size:
        return Size(width=self.width, height=self.height)
    
    def get_width_height(self) -> tuple[float, float]:
        """Возвращает ширину и высоту прямоугольника"""
        return self.width, self.height


class ShapeFactory:
    """Фабрика для создания фигур"""
    
    @staticmethod
    def create_circle(color: Color, position: Point, radius: float) -> Circle:
        """Создает круг"""
        return Circle(color, position, radius)
    
    @staticmethod
    def create_square(color: Color, position: Point, side_length: float) -> Square:
        """Создает квадрат"""
        return Square(color, position, side_length)
    
    @staticmethod
    def create_triangle(color: Color, position: Point, base: float, height: float) -> Triangle:
        """Создает треугольник"""
        return Triangle(color, position, base, height)
    
    @staticmethod
    def create_rectangle(color: Color, position: Point, width: float, height: float) -> Rectangle:
        """Создает прямоугольник"""
        return Rectangle(color, position, width, height)


class ColorFactory:
    """Фабрика для создания цветов"""
    
    @staticmethod
    def create_color(color_type: ColorType) -> Color:
        """Создает цвет по типу"""
        color_map = {
            ColorType.RED: RedColor,
            ColorType.BLUE: BlueColor,
            ColorType.GREEN: GreenColor,
            ColorType.YELLOW: YellowColor
        }
        
        color_class = color_map.get(color_type)
        if not color_class:
            raise ValueError(f"Неподдерживаемый тип цвета: {color_type}")
        
        return color_class()


class ShapeRenderer:
    """Рендерер фигур"""
    
    def __init__(self):
        self.shapes: List[Shape] = []
        print("[ShapeRenderer]: Рендерер фигур инициализирован")
    
    def add_shape(self, shape: Shape) -> None:
        """Добавляет фигуру для рендеринга"""
        self.shapes.append(shape)
        print(f"[ShapeRenderer]: Добавлена фигура: {shape.color.apply_color(shape.shape_type)}")
    
    def render_all(self) -> List[str]:
        """Рендерит все фигуры"""
        print("\n[ShapeRenderer]: Начинаю рендеринг всех фигур...")
        results = []
        
        for i, shape in enumerate(self.shapes, 1):
            result = f"{i}. {shape.draw()}"
            results.append(result)
            print(result)
        
        return results
    
    def get_shapes_by_color(self, color_type: ColorType) -> List[Shape]:
        """Возвращает фигуры определенного цвета"""
        color = ColorFactory.create_color(color_type)
        color_name = color.get_color_name()
        
        filtered_shapes = [shape for shape in self.shapes if shape.color.get_color_name() == color_name]
        print(f"[ShapeRenderer]: Найдено {len(filtered_shapes)} фигур цвета {color_name.lower()}")
        
        return filtered_shapes
    
    def get_shapes_by_type(self, shape_type: str) -> List[Shape]:
        """Возвращает фигуры определенного типа"""
        filtered_shapes = [shape for shape in self.shapes if shape.shape_type == shape_type]
        print(f"[ShapeRenderer]: Найдено {len(filtered_shapes)} фигур типа {shape_type}")
        
        return filtered_shapes
    
    def get_total_area(self) -> float:
        """Возвращает общую площадь всех фигур"""
        total_area = sum(shape.calculate_area() for shape in self.shapes)
        print(f"[ShapeRenderer]: Общая площадь всех фигур: {total_area:.2f}")
        return total_area
    
    def get_shapes_info(self) -> List[Dict[str, Any]]:
        """Возвращает информацию о всех фигурах"""
        return [shape.get_info() for shape in self.shapes]


# Демонстрация использования
def main():
    print("=== Демонстрация хорошей реализации с паттерном Мост ===\n")
    
    # Создаем цвета
    print("--- Создание цветов ---")
    red = ColorFactory.create_color(ColorType.RED)
    blue = ColorFactory.create_color(ColorType.BLUE)
    green = ColorFactory.create_color(ColorType.GREEN)
    yellow = ColorFactory.create_color(ColorType.YELLOW)
    
    print(f"Создан {red.get_color_name()} цвет с кодом {red.get_color_code()}")
    print(f"Создан {blue.get_color_name()} цвет с кодом {blue.get_color_code()}")
    print(f"Создан {green.get_color_name()} цвет с кодом {green.get_color_code()}")
    print(f"Создан {yellow.get_color_name()} цвет с кодом {yellow.get_color_code()}")
    
    print("\n--- Создание фигур ---")
    
    # Создаем фигуры разных типов и цветов
    shapes = [
        ShapeFactory.create_circle(red, Point(10, 10), 5.0),
        ShapeFactory.create_square(blue, Point(20, 20), 4.0),
        ShapeFactory.create_triangle(green, Point(30, 30), 6.0, 8.0),
        ShapeFactory.create_rectangle(yellow, Point(40, 40), 8.0, 6.0),
        ShapeFactory.create_circle(blue, Point(50, 50), 3.0),
        ShapeFactory.create_square(red, Point(60, 60), 7.0)
    ]
    
    print("\n--- Демонстрация независимости абстракции и реализации ---")
    
    # Создаем рендерер и добавляем фигуры
    renderer = ShapeRenderer()
    for shape in shapes:
        renderer.add_shape(shape)
    
    # Рендерим все фигуры
    renderer.render_all()
    
    print("\n--- Изменение цвета фигуры ---")
    # Изменяем цвет первой фигуры
    shapes[0].change_color(green)
    
    print("\n--- Перемещение фигуры ---")
    # Перемещаем вторую фигуру
    shapes[1].move(Point(100, 100))
    
    print("\n--- Фильтрация фигур по цвету ---")
    red_shapes = renderer.get_shapes_by_color(ColorType.RED)
    blue_shapes = renderer.get_shapes_by_color(ColorType.BLUE)
    
    print("\n--- Фильтрация фигур по типу ---")
    circles = renderer.get_shapes_by_type("круг")
    squares = renderer.get_shapes_by_type("квадрат")
    
    print("\n--- Статистика ---")
    total_area = renderer.get_total_area()
    
    print("\n--- Детальная информация о фигурах ---")
    shapes_info = renderer.get_shapes_info()
    for i, info in enumerate(shapes_info, 1):
        print(f"\nФигура {i}:")
        print(f"  Тип: {info['type']}")
        print(f"  Цвет: {info['color']} ({info['color_code']})")
        print(f"  Позиция: ({info['position']['x']}, {info['position']['y']})")
        print(f"  Площадь: {info['area']:.2f}")
        print(f"  Периметр: {info['perimeter']:.2f}")
        print(f"  Размеры: {info['dimensions']['width']} x {info['dimensions']['height']}")
    
    print("\n--- Демонстрация динамического изменения реализации ---")
    
    # Создаем новую фигуру
    new_circle = ShapeFactory.create_circle(red, Point(0, 0), 10.0)
    print(f"Создана новая фигура: {new_circle.draw()}")
    
    # Изменяем цвет во время выполнения
    new_circle.change_color(yellow)
    print(f"После изменения цвета: {new_circle.draw()}")
    
    # Изменяем позицию
    new_circle.move(Point(200, 200))
    print(f"После перемещения: {new_circle.draw()}")


if __name__ == "__main__":
    main()


"""
Плюсы реализации с паттерном Мост:

1. Разделение абстракции и реализации:
   - Фигуры (абстракция) отделены от цветов (реализация)
   - Можно изменять цвета независимо от фигур
   - Легко добавлять новые цвета без изменения фигур

2. Избежание взрывного роста классов:
   - Вместо создания классов для каждой комбинации (RedCircle, BlueCircle, etc.)
   - Используем композицию для объединения фигур и цветов
   - Количество классов растет линейно, а не экспоненциально

3. Гибкость во время выполнения:
   - Можно изменять цвет фигуры динамически
   - Легко переключаться между различными реализациями
   - Поддержка полиморфизма

4. Расширяемость:
   - Легко добавлять новые типы фигур
   - Легко добавлять новые цвета
   - Соблюдается принцип открытости/закрытости

5. Соблюдение SOLID принципов:
   - Single Responsibility: каждый класс отвечает за одну задачу
   - Open/Closed: легко расширять без изменения существующего кода
   - Liskov Substitution: все цвета взаимозаменяемы
   - Interface Segregation: интерфейсы содержат только нужные методы
   - Dependency Inversion: фигуры зависят от абстракции цвета

6. Упрощение тестирования:
   - Можно тестировать фигуры и цвета отдельно
   - Легко мокать цвета для тестирования фигур
   - Низкая связанность между компонентами

7. Переиспользование кода:
   - Цвета можно использовать с любыми фигурами
   - Фигуры можно использовать с любыми цветами
   - Соблюдается принцип DRY

8. Инкапсуляция:
   - Детали реализации цвета скрыты от фигур
   - Фигуры работают только с интерфейсом цвета
   - Четкое разделение ответственности

9. Читаемость кода:
   - Логика фигур отделена от логики цветов
   - Легко понять, что делает каждый компонент
   - Низкий cognitive load при чтении кода

10. Производительность:
    - Нет дублирования кода для каждой комбинации
    - Эффективное использование памяти
    - Оптимизация через композицию
"""
