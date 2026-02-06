from PIL import Image, ImageDraw
import numpy as np
import math
from typing import Dict, Any
from core.base_plugin import BasePlugin


class PatternPlugin(BasePlugin):
    """Плагин для создания геометрических паттернов"""

    def __init__(self):
        super().__init__()
        self.name = "PatternPlugin"
        self.description = "Создает геометрические паттерны"
        self.version = "1.0.0"

    def apply(self, image: Image.Image, params: Dict[str, Any]) -> Image.Image:
        """Применить паттерн к изображению"""
        pattern_type = params.get("pattern_type", "grid")
        color = params.get("color", (0, 0, 0))
        size = params.get("size", 20)
        spacing = params.get("spacing", 10)

        width, height = image.size
        draw = ImageDraw.Draw(image)

        if pattern_type == "grid":
            self._draw_grid(draw, width, height, color, size, spacing)
        elif pattern_type == "dots":
            self._draw_dots(draw, width, height, color, size, spacing)
        elif pattern_type == "lines":
            self._draw_lines(draw, width, height, color, size, spacing)
        elif pattern_type == "circles":
            self._draw_circles(draw, width, height, color, size, spacing)
        elif pattern_type == "hexagon":
            self._draw_hexagons(draw, width, height, color, size)

        return image

    def _draw_grid(
        self,
        draw,
        width: int,
        height: int,
        color: tuple,
        size: int,
        spacing: int,
    ):
        """Нарисовать сетку"""
        for x in range(0, width, spacing):
            draw.line([(x, 0), (x, height)], fill=color, width=1)
        for y in range(0, height, spacing):
            draw.line([(0, y), (width, y)], fill=color, width=1)

    def _draw_dots(
        self,
        draw,
        width: int,
        height: int,
        color: tuple,
        size: int,
        spacing: int,
    ):
        """Нарисовать точки"""
        for x in range(spacing, width, spacing):
            for y in range(spacing, height, spacing):
                draw.ellipse(
                    [x - size // 2, y - size // 2, x + size // 2, y + size // 2],
                    fill=color,
                )

    def _draw_lines(
        self,
        draw,
        width: int,
        height: int,
        color: tuple,
        size: int,
        spacing: int,
    ):
        """Нарисовать диагональные линии"""
        for y in range(-height, height + width, spacing):
            draw.line([(0, y), (width, y + width)], fill=color, width=size)

    def _draw_circles(
        self,
        draw,
        width: int,
        height: int,
        color: tuple,
        size: int,
        spacing: int,
    ):
        """Нарисовать концентрические окружности"""
        center_x, center_y = width // 2, height // 2
        max_radius = math.sqrt(center_x**2 + center_y**2)

        for radius in range(size, int(max_radius), spacing):
            draw.ellipse(
                [
                    center_x - radius,
                    center_y - radius,
                    center_x + radius,
                    center_y + radius,
                ],
                outline=color,
                width=2,
            )

    def _draw_hexagons(
        self,
        draw,
        width: int,
        height: int,
        color: tuple,
        size: int,
    ):
        """Нарисовать шестиугольники"""
        hex_height = size * 2
        hex_width = math.sqrt(3) * size
        vert_spacing = hex_height * 0.75

        for row in range(int(height / vert_spacing) + 1):
            for col in range(int(width / hex_width) + 2):
                x = col * hex_width
                y = row * vert_spacing

                if row % 2 == 1:
                    x += hex_width / 2

                hex_points = self._get_hexagon_points(x, y, size)
                if all(0 <= px <= width and 0 <= py <= height for px, py in hex_points):
                    draw.polygon(hex_points, outline=color, width=2)

    def _get_hexagon_points(self, center_x: float, center_y: float, size: int) -> list:
        """Получить точки шестиугольника"""
        points = []
        for i in range(6):
            angle = math.pi / 3 * i
            x = center_x + size * math.cos(angle)
            y = center_y + size * math.sin(angle)
            points.append((x, y))
        return points

    def get_parameters(self) -> Dict[str, Any]:
        """Получить параметры плагина"""
        return {
            "pattern_type": "grid",  # grid, dots, lines, circles, hexagon
            "color": (0, 0, 0),
            "size": 20,
            "spacing": 10,
        }
