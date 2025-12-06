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
