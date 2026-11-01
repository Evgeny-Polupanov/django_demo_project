import math
from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum
from typing import Any


class ColorType(Enum):
    RED = "red"
    GREEN = "green"
    BLUE = "blue"


class ShapeType(Enum):
    CIRCLE = "circle"
    SQUARE = "square"
    TRIANGLE = "triangle"
    RECTANGLE = "rectangle"


@dataclass
class Point:
    x: float
    y: float


@dataclass
class Size:
    width: float
    height: float


class Color(ABC):
    @abstractmethod
    def get_color_name(self) -> str:
        pass

    @abstractmethod
    def get_color_code(self) -> str:
        pass

    @abstractmethod
    def get_rgb_values(self) -> tuple[int, int, int]:
        pass

    @abstractmethod
    def apply_color(self, shape_name: str) -> str:
        pass


class RedColor(Color):
    def get_color_name(self) -> str:
        return "red"

    def get_color_code(self) -> str:
        return "#FF0000"

    def get_rgb_values(self) -> tuple[int, int, int]:
        return (255, 0, 0)

    def apply_color(self, shape_name: str) -> str:
        return f"Red {shape_name}"


class GreenColor(Color):
    def get_color_name(self) -> str:
        return "green"

    def get_color_code(self) -> str:
        return "#00FF00"

    def get_rgb_values(self) -> tuple[int, int, int]:
        return (0, 255, 0)

    def apply_color(self, shape_name: str) -> str:
        return f"Green {shape_name}"


class Shape(ABC):
    def __init__(self, color: Color, position: Point):
        self.color = color
        self.position = position
        self.shape_type = self._get_shape_type()
        print(f"[Shape]: Создана {self.color.apply_color(self.shape_type)} в позиции {position.x}, {position.y}")

    @abstractmethod
    def _get_shape_type(self) -> str:
        pass

    @abstractmethod
    def calculate_area(self) -> float:
        pass

    @abstractmethod
    def calculate_perimeter(self) -> float:
        pass

    @abstractmethod
    def get_dimensions(self) -> Size:
        pass

    def draw(self) -> str:
        color_name = self.color.get_color_name()
        shape_name = self.shape_type
        area = self.calculate_area()
        perimeter = self.calculate_perimeter()

        return f"Рисую {color_name.lower()} {shape_name} в позиции ({self.position.x},{self.position.y}) \
         с площадью {area:.2f} и периметром {perimeter:2f}"

    def change_color(self, new_color: Color) -> None:
        old_color = self.color.get_color_name()
        self.color = new_color
        new_color_name = new_color.get_color_name()
        print(f"[Shape] Цвет {self.shape_type} изменен с {old_color.lower()} на {new_color_name.lower()}")

    def move(self, new_position: Point) -> None:
        old_pos = f"({self.position.x},{self.position.y})"
        self.position = new_position
        new_pos = f"({new_position.x},{new_position.y})"
        print(f"[Shape] {self.shape_type} перемещена с позиции {old_pos} на позицию {new_pos}")

    def get_info(self) -> dict[str, Any]:
        dimensions = self.get_dimensions()
        return {
            "type": self.shape_type,
            "color": self.color.get_color_name(),
            "color_code": self.color.get_color_code(),
            "position": {"x": self.position.x, "y": self.position.y},
            "area": self.calculate_area(),
            "perimeter": self.calculate_perimeter(),
            "dimensions": {"width": dimensions.width, "height": dimensions.height},
        }


class Circle(Shape):
    def __init__(self, color: Color, position: Point, radius: float):
        self.radius = radius
        super().__init__(color, position)

    def _get_shape_type(self) -> str:
        return "Circle"

    def calculate_area(self) -> float:
        return math.pi * (self.radius ** 2)

    def calculate_perimeter(self) -> float:
        return 2 * math.pi * self.radius

    def get_dimensions(self) -> Size:
        diameter = 2 * self.radius
        return Size(width=diameter, height=diameter)

    def get_radius(self):
        return self.radius


class Square(Shape):
    def __init__(self, color: Color, position: Point, side_length: float) -> None:
        self.side_length = side_length
        super().__init__(color, position)

    def _get_shape_type(self) -> str:
        return "Square"

    def calculate_area(self) -> float:
        return self.side_length ** 2

    def calculate_perimeter(self) -> float:
        return 4 * self.side_length

    def get_dimensions(self) -> Size:
        return Size(width=self.side_length, height=self.side_length)

    def get_side_length(self) -> float:
        return self.side_length


class Triangle(Shape):
    def __init__(self, color: Color, position: Point, base: float, height: float):
        self.base = base
        self.height = height
        super().__init__(color, position)

    def _get_shape_type(self) -> str:
        return "Triangle"

    def calculate_area(self) -> float:
        return 0.5 * self.base * self.height

    def calculate_perimeter(self) -> float:
        side = math.sqrt((self.base / 2) ** 2 + self.height ** 2)
        return self.base + 2 * side

    def get_dimensions(self) -> Size:
        return Size(width=self.base, height=self.height)

    def get_base_height(self) -> tuple[float, float]:
        return self.base, self.height


class Rectangle(Shape):
    def __init__(self, color: Color, position: Point, width: float, height: float):
        self.width = width
        self.height = height
        super().__init__(color, position)

    def _get_shape_type(self) -> str:
        return "Rectangle"

    def calculate_area(self) -> float:
        return self.width * self.height

    def calculate_perimeter(self) -> float:
        return 2 * (self.width + self.height)

    def get_dimensions(self) -> Size:
        return Size(width=self.width, height=self.height)

    def get_width_height(self) -> tuple[float, float]:
        return self.width, self.height


class ShapeFactory:
    @staticmethod
    def create_circle(color: Color, position: Point, radius: float) -> Circle:
        return Circle(color, position, radius)

    @staticmethod
    def create_square(color: Color, position: Point, side_length: float) -> Square:
        return Square(color, position, side_length)

    @staticmethod
    def create_triangle(color: Color, position: Point, base: float, height: float) -> Triangle:
        return Triangle(color, position, base, height)

    @staticmethod
    def create_rectangle(color: Color, position: Point, width: float, height: float) -> Rectangle:
        return Rectangle(color, position, width, height)


class ColorFactory:
    @staticmethod
    def create_color(color_type: ColorType) -> Color:
        color_map = {
            ColorType.RED: RedColor,
            ColorType.GREEN: GreenColor,
        }

        color_class = color_map.get(color_type)
        if not color_class:
            raise ValueError(f"Unsupported color type: {color_type}")

        return color_class()


class ShapeRenderer:
    def __init__(self):
        self.shapes: list[Shape] = []
        print("[ShapeRenderer]: Shape renderer initialized")

    def add_shape(self, shape: Shape) -> None:
        self.shapes.append(shape)
        print(f"[ShapeRenderer]: Added shape: {shape.color.apply_color(shape.shape_type)}")

    def render_all(self) -> list[str]:
        print("[ShapeRenderer]: Rendering all shapes")
        results = []

        for i, shape in enumerate(self.shapes, 1):
            result = f"{i}. {shape.draw()}"
            results.append(result)
            print(result)

        return results

    def get_shapes_by_color(self, color_type: ColorType) -> list[Shape]:
        color = ColorFactory.create_color(color_type)
        color_name = color.get_color_name()

        filtered_shapes = [shape for shape in self.shapes if shape.color.get_color_name() == color_name]
        print(f"[ShapeRenderer]: Found {len(filtered_shapes)} shapes of {color_name.lower()} color")

        return filtered_shapes

    def get_shapes_by_type(self, shape_type: ShapeType) -> list[Shape]:
        filtered_shapes = [shape for shape in self.shapes if shape.shape_type == shape_type]
        print(f"[ShapeRenderer]: Found {len(filtered_shapes)} shapes of {shape_type}")

        return filtered_shapes

    def get_total_area(self) -> float:
        total_area = sum(shape.calculate_area() for shape in self.shapes)
        print(f"[ShapeRenderer]: Total area is {total_area:.2f}")
        return total_area

    def get_shapes_info(self) -> list[dict[str, Any]]:
        return [shape.get_info() for shape in self.shapes]


def main():
    red = ColorFactory.create_color(ColorType.RED)
    green = ColorFactory.create_color(ColorType.GREEN)

    print(f"Created {red.get_color_name()} color with the code of {red.get_color_code()}")
    print(f"Created {green.get_color_name()} color with the code of {green.get_color_code()}")

    shapes = [
        ShapeFactory.create_circle(red, Point(10, 10), 5.0),
        ShapeFactory.create_rectangle(green, Point(10, 10), 5.0, 5.0),
    ]

    renderer = ShapeRenderer()
    for shape in shapes:
        renderer.add_shape(shape)

    renderer.render_all()

    shapes[0].change_color(green)
    shapes[1].move(Point(100, 100))

    renderer.get_shapes_by_type(ShapeType.CIRCLE)
    renderer.get_total_area()

    shapes_info = renderer.get_shapes_info()
    for i, info in enumerate(shapes_info, 1):
        print(f"{i}. {info}")

if __name__ == "__main__":
    main()
