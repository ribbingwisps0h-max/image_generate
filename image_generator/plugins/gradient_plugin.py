from PIL import Image, ImageDraw
from typing import Dict, Any
import numpy as np
from core.base_plugin import BasePlugin


class GradientPlugin(BasePlugin):
    """Плагин для создания градиентов"""

    def __init__(self):
        super().__init__()
        self.name = "GradientPlugin"
        self.description = "Создает градиентные заливки"
        self.version = "1.0.0"

    def apply(self, image: Image.Image, params: Dict[str, Any]) -> Image.Image:
        """Применить градиент к изображению"""
        gradient_type = params.get("gradient_type", "overlay")
        start_color = params.get("start_color", (255, 0, 0))
        end_color = params.get("end_color", (0, 0, 255))
        direction = params.get("direction", "horizontal")
        opacity = params.get("opacity", 1.0)

        width, height = image.size
        gradient = self._create_gradient(
            width, height, start_color, end_color, direction
        )

        if gradient_type == "replace":
            return gradient
        else:  # overlay
            return self._blend_images(image, gradient, opacity)

    def _create_gradient(
        self,
        width: int,
        height: int,
        start_color: tuple,
        end_color: tuple,
        direction: str,
    ) -> Image.Image:
        """Создать градиентное изображение"""
        gradient = Image.new("RGB", (width, height))
        draw = ImageDraw.Draw(gradient)

        if direction == "horizontal":
            for x in range(width):
                ratio = x / width
                r = int(start_color[0] + (end_color[0] - start_color[0]) * ratio)
                g = int(start_color[1] + (end_color[1] - start_color[1]) * ratio)
                b = int(start_color[2] + (end_color[2] - start_color[2]) * ratio)
                draw.line([(x, 0), (x, height)], fill=(r, g, b))
        elif direction == "vertical":
            for y in range(height):
                ratio = y / height
                r = int(start_color[0] + (end_color[0] - start_color[0]) * ratio)
                g = int(start_color[1] + (end_color[1] - start_color[1]) * ratio)
                b = int(start_color[2] + (end_color[2] - start_color[2]) * ratio)
                draw.line([(0, y), (width, y)], fill=(r, g, b))
        elif direction == "diagonal":
            for y in range(height):
                for x in range(width):
                    ratio = (x + y) / (width + height)
                    r = int(start_color[0] + (end_color[0] - start_color[0]) * ratio)
                    g = int(start_color[1] + (end_color[1] - start_color[1]) * ratio)
                    b = int(start_color[2] + (end_color[2] - start_color[2]) * ratio)
                    gradient.putpixel((x, y), (r, g, b))

        return gradient

    def _blend_images(
        self, base: Image.Image, overlay: Image.Image, opacity: float
    ) -> Image.Image:
        """Смешать два изображения"""
        if opacity >= 1.0:
            return overlay
        elif opacity <= 0.0:
            return base

        base_array = np.array(base)
        overlay_array = np.array(overlay)

        result = (base_array * (1 - opacity) + overlay_array * opacity).astype(np.uint8)
        return Image.fromarray(result)

    def get_parameters(self) -> Dict[str, Any]:
        """Получить параметры плагина"""
        return {
            "gradient_type": "overlay",  # overlay, replace
            "start_color": (255, 0, 0),
            "end_color": (0, 0, 255),
            "direction": "horizontal",  # horizontal, vertical, diagonal
            "opacity": 1.0,
        }
