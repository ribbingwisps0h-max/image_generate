from PIL import Image, ImageDraw
import numpy as np
from typing import Dict, Any, Optional, List
import colorsys
import random
import math
from .plugin_manager import PluginManager


class ImageEngine:
    """Основной движок генерации и обработки изображений"""

    def __init__(self):
        self.plugin_manager = PluginManager()
        self.current_image: Optional[Image.Image] = None

    def create_blank_image(
        self, width: int, height: int, color: tuple = (255, 255, 255)
    ) -> Image.Image:
        """Создать пустое изображение с указанными параметрами"""
        self.current_image = Image.new("RGB", (width, height), color)
        return self.current_image

    def apply_plugin(self, plugin_name: str, params: Dict[str, Any]) -> bool:
        """Применить плагин к текущему изображению"""
        if self.current_image is None:
            return False

        plugin = self.plugin_manager.get_plugin(plugin_name)
        if plugin is None:
            return False

        if not plugin.validate_params(params):
            return False

        try:
            self.current_image = plugin.apply(self.current_image, params)
            return True
        except Exception as e:
            print(f"Ошибка применения плагина {plugin_name}: {e}")
            return False

    def apply_multiple_plugins(self, plugin_configs: List[Dict[str, Any]]) -> bool:
        """Применить несколько плагинов последовательно"""
        success = True
        for config in plugin_configs:
            plugin_name = config.get("plugin")
            if plugin_name is None:
                continue
            params = config.get("params", {})
            if not self.apply_plugin(plugin_name, params):
                success = False
        return success

    def get_current_image(self) -> Optional[Image.Image]:
        """Получить текущее изображение"""
        return self.current_image

    def save_image(self, filepath: str, format: str = "PNG", quality: int = 95) -> bool:
        """Сохранить текущее изображение в файл"""
        if self.current_image is None:
            return False

        try:
            if format.upper() == "JPEG":
                self.current_image.save(filepath, format=format, quality=quality)
            else:
                self.current_image.save(filepath, format=format)
            return True
        except Exception as e:
            print(f"Ошибка сохранения изображения: {e}")
            return False

    def generate_perlin_noise(
        self, width: int, height: int, scale: float = 100.0, octaves: int = 4
    ) -> np.ndarray:
        """Генерация шума Перлина"""

        def fade(t):
            return t * t * t * (t * (t * 6 - 15) + 10)

        def lerp(t, a, b):
            return a + t * (b - a)

        def grad(hash_val, x, y):
            h = hash_val & 3
            u = x if h < 2 else y
            v = y if h < 2 else x
            return (u if (h & 1) == 0 else -u) + (v if (h & 2) == 0 else -v)

        permutation = list(range(256))
        random.shuffle(permutation)
        p = permutation + permutation

        noise = np.zeros((height, width))

        for y in range(height):
            for x in range(width):
                xf = x / scale
                yf = y / scale

                xi = int(xf) & 255
                yi = int(yf) & 255

                xf -= int(xf)
                yf -= int(yf)

                u = fade(xf)
                v = fade(yf)

                a = p[xi] + yi
                aa = p[a]
                ab = p[a + 1]
                b = p[xi + 1] + yi
                ba = p[b]
                bb = p[b + 1]

                noise[y, x] = lerp(
                    v,
                    lerp(u, grad(p[aa], xf, yf), grad(p[ba], xf - 1, yf)),
                    lerp(u, grad(p[ab], xf, yf - 1), grad(p[bb], xf - 1, yf - 1)),
                )

        return noise

    def create_gradient(
        self,
        width: int,
        height: int,
        start_color: tuple,
        end_color: tuple,
        direction: str = "horizontal",
    ) -> Image.Image:
        """Создать градиент"""
        image = Image.new("RGB", (width, height))
        draw = ImageDraw.Draw(image)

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

        return image

    def create_radial_gradient(
        self, width: int, height: int, center_color: tuple, edge_color: tuple
    ) -> Image.Image:
        """Создать радиальный градиент"""
        image = Image.new("RGB", (width, height))
        pixels = image.load()
        if pixels is None:
            return image

        center_x, center_y = width // 2, height // 2
        max_radius = math.sqrt(center_x**2 + center_y**2)

        for y in range(height):
            for x in range(width):
                distance = math.sqrt((x - center_x) ** 2 + (y - center_y) ** 2)
                ratio = min(distance / max_radius, 1.0)

                r = int(center_color[0] + (edge_color[0] - center_color[0]) * ratio)
                g = int(center_color[1] + (edge_color[1] - center_color[1]) * ratio)
                b = int(center_color[2] + (edge_color[2] - center_color[2]) * ratio)

                pixels[x, y] = (r, g, b)

        return image
