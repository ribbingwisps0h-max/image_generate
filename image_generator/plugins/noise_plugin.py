from PIL import Image, ImageDraw
import numpy as np
import random
from typing import Dict, Any
from core.base_plugin import BasePlugin


class NoisePlugin(BasePlugin):
    """Плагин для генерации различных видов шума"""

    def __init__(self):
        super().__init__()
        self.name = "NoisePlugin"
        self.description = "Добавляет шум к изображению"
        self.version = "1.0.0"

    def apply(self, image: Image.Image, params: Dict[str, Any]) -> Image.Image:
        """Применить шум к изображению"""
        noise_type = params.get("noise_type", "white")
        intensity = params.get("intensity", 50)

        img_array = np.array(image)

        if noise_type == "white":
            noise = np.random.randint(0, intensity * 2 + 1, img_array.shape) - intensity
            result = np.clip(img_array.astype(int) + noise, 0, 255)
        elif noise_type == "gaussian":
            noise = np.random.normal(0, intensity, img_array.shape)
            result = np.clip(img_array.astype(float) + noise, 0, 255)
        elif noise_type == "salt_pepper":
            result = img_array.copy()
            height, width = result.shape[:2]
            num_pixels = int(height * width * intensity / 1000)

            for _ in range(num_pixels):
                y = random.randint(0, height - 1)
                x = random.randint(0, width - 1)
                if random.random() < 0.5:
                    result[y, x] = [255, 255, 255]  # Salt
                else:
                    result[y, x] = [0, 0, 0]  # Pepper
        else:
            return image

        return Image.fromarray(result.astype(np.uint8))

    def get_parameters(self) -> Dict[str, Any]:
        """Получить параметры плагина"""
        return {
            "noise_type": "white",  # white, gaussian, salt_pepper
            "intensity": 50,
        }
