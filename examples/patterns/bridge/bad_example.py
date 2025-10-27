from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum
import math


class ColorType(Enum):
    """Типы цветов"""
    RED = "red"
    BLUE = "blue"
    GREEN = "green"
    YELLOW = "yellow"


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


class RedCircle:
    """Плохая реализация красного круга без паттерна Мост"""
    
    def __init__(self, position: Point, radius: float):
        self.position = position
        self.radius = radius
        self.color = "красный"
        self.color_code = "#FF0000"
        self.rgb_values = (255, 0, 0)
        print(f"[RedCircle]: Создан красный круг в позиции ({position.x}, {position.y}) с радиусом {radius}")
    
    def calculate_area(self) -> float:
        return math.pi * self.radius ** 2
    
    def calculate_perimeter(self) -> float:
        return 2 * math.pi * self.radius
    
    def get_dimensions(self) -> Size:
        diameter = 2 * self.radius
        return Size(width=diameter, height=diameter)
    
    def draw(self) -> str:
        area = self.calculate_area()
        perimeter = self.calculate_perimeter()
        return f"Рисую красный круг в позиции ({self.position.x}, {self.position.y}) с площадью {area:.2f} и периметром {perimeter:.2f}"
    
    def change_color(self, new_color: str) -> None:
        old_color = self.color
        self.color = new_color
        print(f"[RedCircle]: Цвет круга изменен с {old_color} на {new_color}")
    
    def move(self, new_position: Point) -> None:
        old_pos = f"({self.position.x}, {self.position.y})"
        self.position = new_position
        new_pos = f"({new_position.x}, {new_position.y})"
        print(f"[RedCircle]: Круг перемещен с позиции {old_pos} на позицию {new_pos}")


class BlueCircle:
    """Плохая реализация синего круга без паттерна Мост"""
    
    def __init__(self, position: Point, radius: float):
        self.position = position
        self.radius = radius
        self.color = "синий"
        self.color_code = "#0000FF"
        self.rgb_values = (0, 0, 255)
        print(f"[BlueCircle]: Создан синий круг в позиции ({position.x}, {position.y}) с радиусом {radius}")
    
    def calculate_area(self) -> float:
        return math.pi * self.radius ** 2
    
    def calculate_perimeter(self) -> float:
        return 2 * math.pi * self.radius
    
    def get_dimensions(self) -> Size:
        diameter = 2 * self.radius
        return Size(width=diameter, height=diameter)
    
    def draw(self) -> str:
        area = self.calculate_area()
        perimeter = self.calculate_perimeter()
        return f"Рисую синий круг в позиции ({self.position.x}, {self.position.y}) с площадью {area:.2f} и периметром {perimeter:.2f}"
    
    def change_color(self, new_color: str) -> None:
        old_color = self.color
        self.color = new_color
        print(f"[BlueCircle]: Цвет круга изменен с {old_color} на {new_color}")
    
    def move(self, new_position: Point) -> None:
        old_pos = f"({self.position.x}, {self.position.y})"
        self.position = new_position
        new_pos = f"({new_position.x}, {new_position.y})"
        print(f"[BlueCircle]: Круг перемещен с позиции {old_pos} на позицию {new_pos}")


class RedSquare:
    """Плохая реализация красного квадрата без паттерна Мост"""
    
    def __init__(self, position: Point, side_length: float):
        self.position = position
        self.side_length = side_length
        self.color = "красный"
        self.color_code = "#FF0000"
        self.rgb_values = (255, 0, 0)
        print(f"[RedSquare]: Создан красный квадрат в позиции ({position.x}, {position.y}) со стороной {side_length}")
    
    def calculate_area(self) -> float:
        return self.side_length ** 2
    
    def calculate_perimeter(self) -> float:
        return 4 * self.side_length
    
    def get_dimensions(self) -> Size:
        return Size(width=self.side_length, height=self.side_length)
    
    def draw(self) -> str:
        area = self.calculate_area()
        perimeter = self.calculate_perimeter()
        return f"Рисую красный квадрат в позиции ({self.position.x}, {self.position.y}) с площадью {area:.2f} и периметром {perimeter:.2f}"
    
    def change_color(self, new_color: str) -> None:
        old_color = self.color
        self.color = new_color
        print(f"[RedSquare]: Цвет квадрата изменен с {old_color} на {new_color}")
    
    def move(self, new_position: Point) -> None:
        old_pos = f"({self.position.x}, {self.position.y})"
        self.position = new_position
        new_pos = f"({new_position.x}, {new_position.y})"
        print(f"[RedSquare]: Квадрат перемещен с позиции {old_pos} на позицию {new_pos}")


class BlueSquare:
    """Плохая реализация синего квадрата без паттерна Мост"""
    
    def __init__(self, position: Point, side_length: float):
        self.position = position
        self.side_length = side_length
        self.color = "синий"
        self.color_code = "#0000FF"
        self.rgb_values = (0, 0, 255)
        print(f"[BlueSquare]: Создан синий квадрат в позиции ({position.x}, {position.y}) со стороной {side_length}")
    
    def calculate_area(self) -> float:
        return self.side_length ** 2
    
    def calculate_perimeter(self) -> float:
        return 4 * self.side_length
    
    def get_dimensions(self) -> Size:
        return Size(width=self.side_length, height=self.side_length)
    
    def draw(self) -> str:
        area = self.calculate_area()
        perimeter = self.calculate_perimeter()
        return f"Рисую синий квадрат в позиции ({self.position.x}, {self.position.y}) с площадью {area:.2f} и периметром {perimeter:.2f}")
    
    def change_color(self, new_color: str) -> None:
        old_color = self.color
        self.color = new_color
        print(f"[BlueSquare]: Цвет квадрата изменен с {old_color} на {new_color}")
    
    def move(self, new_position: Point) -> None:
        old_pos = f"({self.position.x}, {self.position.y})"
        self.position = new_position
        new_pos = f"({new_position.x}, {new_position.y})"
        print(f"[BlueSquare]: Квадрат перемещен с позиции {old_pos} на позицию {new_pos}")


class GreenTriangle:
    """Плохая реализация зеленого треугольника без паттерна Мост"""
    
    def __init__(self, position: Point, base: float, height: float):
        self.position = position
        self.base = base
        self.height = height
        self.color = "зеленый"
        self.color_code = "#00FF00"
        self.rgb_values = (0, 255, 0)
        print(f"[GreenTriangle]: Создан зеленый треугольник в позиции ({position.x}, {position.y}) с основанием {base} и высотой {height}")
    
    def calculate_area(self) -> float:
        return 0.5 * self.base * self.height
    
    def calculate_perimeter(self) -> float:
        # Для простоты считаем равнобедренный треугольник
        side = math.sqrt((self.base / 2) ** 2 + self.height ** 2)
        return self.base + 2 * side
    
    def get_dimensions(self) -> Size:
        return Size(width=self.base, height=self.height)
    
    def draw(self) -> str:
        area = self.calculate_area()
        perimeter = self.calculate_perimeter()
        return f"Рисую зеленый треугольник в позиции ({self.position.x}, {self.position.y}) с площадью {area:.2f} и периметром {perimeter:.2f}"
    
    def change_color(self, new_color: str) -> None:
        old_color = self.color
        self.color = new_color
        print(f"[GreenTriangle]: Цвет треугольника изменен с {old_color} на {new_color}")
    
    def move(self, new_position: Point) -> None:
        old_pos = f"({self.position.x}, {self.position.y})"
        self.position = new_position
        new_pos = f"({new_position.x}, {new_position.y})"
        print(f"[GreenTriangle]: Треугольник перемещен с позиции {old_pos} на позицию {new_pos}")


class YellowRectangle:
    """Плохая реализация желтого прямоугольника без паттерна Мост"""
    
    def __init__(self, position: Point, width: float, height: float):
        self.position = position
        self.width = width
        self.height = height
        self.color = "желтый"
        self.color_code = "#FFFF00"
        self.rgb_values = (255, 255, 0)
        print(f"[YellowRectangle]: Создан желтый прямоугольник в позиции ({position.x}, {position.y}) с размерами {width}x{height}")
    
    def calculate_area(self) -> float:
        return self.width * self.height
    
    def calculate_perimeter(self) -> float:
        return 2 * (self.width + self.height)
    
    def get_dimensions(self) -> Size:
        return Size(width=self.width, height=self.height)
    
    def draw(self) -> str:
        area = self.calculate_area()
        perimeter = self.calculate_perimeter()
        return f"Рисую желтый прямоугольник в позиции ({self.position.x}, {self.position.y}) с площадью {area:.2f} и периметром {perimeter:.2f}"
    
    def change_color(self, new_color: str) -> None:
        old_color = self.color
        self.color = new_color
        print(f"[YellowRectangle]: Цвет прямоугольника изменен с {old_color} на {new_color}")
    
    def move(self, new_position: Point) -> None:
        old_pos = f"({self.position.x}, {self.position.y})"
        self.position = new_position
        new_pos = f"({new_position.x}, {new_position.y})"
        print(f"[YellowRectangle]: Прямоугольник перемещен с позиции {old_pos} на позицию {new_pos}")


class ShapeRenderer:
    """Плохая реализация рендерера фигур без паттерна Мост"""
    
    def __init__(self):
        self.shapes: List[Any] = []
        print("[ShapeRenderer]: Рендерер фигур инициализирован")
    
    def add_shape(self, shape: Any) -> None:
        """Добавляет фигуру для рендеринга"""
        self.shapes.append(shape)
        print(f"[ShapeRenderer]: Добавлена фигура: {shape.color} {shape.__class__.__name__.lower()}")
    
    def render_all(self) -> List[str]:
        """Рендерит все фигуры"""
        print("\n[ShapeRenderer]: Начинаю рендеринг всех фигур...")
        results = []
        
        for i, shape in enumerate(self.shapes, 1):
            result = f"{i}. {shape.draw()}"
            results.append(result)
            print(result)
        
        return results
    
    def get_shapes_by_color(self, color: str) -> List[Any]:
        """Возвращает фигуры определенного цвета"""
        filtered_shapes = [shape for shape in self.shapes if shape.color == color]
        print(f"[ShapeRenderer]: Найдено {len(filtered_shapes)} фигур цвета {color}")
        
        return filtered_shapes
    
    def get_total_area(self) -> float:
        """Возвращает общую площадь всех фигур"""
        total_area = sum(shape.calculate_area() for shape in self.shapes)
        print(f"[ShapeRenderer]: Общая площадь всех фигур: {total_area:.2f}")
        return total_area


# Демонстрация использования
def main():
    print("=== Демонстрация плохой реализации без паттерна Мост ===\n")
    
    print("--- Создание фигур ---")
    
    # Создаем фигуры - каждая комбинация требует отдельного класса
    shapes = [
        RedCircle(Point(10, 10), 5.0),
        BlueCircle(Point(20, 20), 3.0),
        RedSquare(Point(30, 30), 4.0),
        BlueSquare(Point(40, 40), 6.0),
        GreenTriangle(Point(50, 50), 8.0, 6.0),
        YellowRectangle(Point(60, 60), 10.0, 5.0)
    ]
    
    print("\n--- Проблемы текущей реализации ---")
    print("1. Взрывной рост классов:")
    print("   - Для 4 типов фигур и 4 цветов нужно 16 классов")
    print("   - При добавлении нового цвета нужно создать 4 новых класса")
    print("   - При добавлении новой фигуры нужно создать 4 новых класса")
    
    print("\n2. Дублирование кода:")
    print("   - Логика расчета площади повторяется в каждом классе")
    print("   - Логика изменения цвета дублируется")
    print("   - Логика перемещения фигур повторяется")
    
    print("\n--- Использование фигур ---")
    
    # Создаем рендерер и добавляем фигуры
    renderer = ShapeRenderer()
    for shape in shapes:
        renderer.add_shape(shape)
    
    # Рендерим все фигуры
    renderer.render_all()
    
    print("\n--- Фильтрация фигур по цвету ---")
    red_shapes = renderer.get_shapes_by_color("красный")
    blue_shapes = renderer.get_shapes_by_color("синий")
    
    print("\n--- Статистика ---")
    total_area = renderer.get_total_area()
    
    print("\n--- Демонстрация проблем ---")
    
    # Проблема 1: Невозможно изменить цвет фигуры на другой существующий цвет
    print("\n1. Проблема изменения цвета:")
    print("   - Нельзя изменить красный круг на синий круг")
    print("   - Нужно создавать новый объект синего круга")
    print("   - Теряется состояние объекта (позиция, размер)")
    
    # Проблема 2: Сложность добавления новых цветов
    print("\n2. Проблема добавления новых цветов:")
    print("   - Для добавления зеленого цвета нужно создать:")
    print("     - GreenCircle")
    print("     - GreenSquare") 
    print("     - GreenTriangle")
    print("     - GreenRectangle")
    print("   - И так для каждой новой фигуры!")
    
    # Проблема 3: Сложность добавления новых фигур
    print("\n3. Проблема добавления новых фигур:")
    print("   - Для добавления овала нужно создать:")
    print("     - RedOval")
    print("     - BlueOval")
    print("     - GreenOval")
    print("     - YellowOval")
    print("   - И так для каждого нового цвета!")
    
    print("\n--- Демонстрация невозможности динамического изменения ---")
    
    # Пытаемся изменить цвет (это не работает правильно)
    print("\nПопытка изменить цвет красного круга:")
    shapes[0].change_color("синий")  # Это только меняет строку, но не поведение!
    print("Проблема: цвет изменился только в строке, но RGB значения остались красными!")
    print(f"RGB значения: {shapes[0].rgb_values}")  # Все еще (255, 0, 0)
    
    print("\n--- Подсчет количества классов ---")
    print("Текущие классы:")
    print("- RedCircle, BlueCircle")
    print("- RedSquare, BlueSquare") 
    print("- GreenTriangle")
    print("- YellowRectangle")
    print("Всего: 6 классов для 6 комбинаций")
    print("\nЕсли добавить еще 2 цвета (зеленый и желтый) для всех фигур:")
    print("- Нужно будет создать еще 8 классов!")
    print("- Общее количество: 14 классов")
    print("\nЕсли добавить еще 2 фигуры (овал и ромб):")
    print("- Нужно будет создать еще 16 классов!")
    print("- Общее количество: 30 классов!")
    print("\nЭто экспоненциальный рост сложности!")


if __name__ == "__main__":
    main()


"""
Чем плох этот код:

1. Взрывной рост классов:
   - Каждая комбинация фигура-цвет требует отдельного класса
   - Количество классов растет экспоненциально
   - При добавлении нового цвета нужно создавать классы для всех фигур
   - При добавлении новой фигуры нужно создавать классы для всех цветов

2. Дублирование кода:
   - Логика расчета площади повторяется в каждом классе
   - Логика изменения цвета дублируется
   - Логика перемещения фигур повторяется
   - Нарушение принципа DRY

3. Нарушение принципа единственной ответственности:
   - Классы отвечают и за форму фигуры, и за цвет
   - Смешана логика геометрии с логикой цвета
   - Сложно тестировать отдельные аспекты

4. Сложность расширения:
   - Добавление нового цвета требует изменения множества классов
   - Добавление новой фигуры требует создания множества классов
   - Высокий риск внесения ошибок при изменениях

5. Нарушение принципа открытости/закрытости:
   - Код закрыт для расширения, но открыт для модификации
   - Каждое изменение требует правки множества мест

6. Сложность тестирования:
   - Нужно тестировать каждую комбинацию отдельно
   - Сложно изолировать тестирование формы от цвета
   - Высокая связанность между тестами

7. Плохая читаемость:
   - Много похожих классов с похожей логикой
   - Сложно понять различия между классами
   - Высокий cognitive load при чтении кода

8. Отсутствие гибкости:
   - Невозможно изменить цвет фигуры во время выполнения
   - Сложно создавать фигуры с динамическими цветами
   - Нет поддержки полиморфизма

9. Проблемы с производительностью:
   - Много дублированного кода
   - Неэффективное использование памяти
   - Отсутствие оптимизации

10. Нарушение принципов SOLID:
    - Single Responsibility: классы отвечают за несколько вещей
    - Open/Closed: сложно расширять без изменения
    - Liskov Substitution: классы не взаимозаменяемы
    - Interface Segregation: нет четких интерфейсов
    - Dependency Inversion: жесткие зависимости
"""
