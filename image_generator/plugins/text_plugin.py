from PIL import Image, ImageDraw, ImageFont
from typing import Dict, Any, Optional
import os
from core.base_plugin import BasePlugin


class TextPlugin(BasePlugin):
    """Плагин для добавления текста на изображение"""

    def __init__(self):
        super().__init__()
        self.name = "TextPlugin"
        self.description = "Добавляет текст на изображение"
        self.version = "1.0.0"

    def apply(self, image: Image.Image, params: Dict[str, Any]) -> Image.Image:
        """Применить текст к изображению"""
        text = params.get("text", "Sample Text")
        x = params.get("x", image.width // 2)
        y = params.get("y", image.height // 2)
        font_size = params.get("font_size", 24)
        color = params.get("color", (0, 0, 0))
        font_path = params.get("font_path", None)
        anchor = params.get("anchor", "mm")

        draw = ImageDraw.Draw(image)

        try:
            if font_path and os.path.exists(font_path):
                font = ImageFont.truetype(font_path, font_size)
            else:
                font = ImageFont.load_default()
        except Exception:
            font = ImageFont.load_default()

        draw.text((x, y), text, fill=color, font=font, anchor=anchor)

        return image

    def get_parameters(self) -> Dict[str, Any]:
        """Получить параметры плагина"""
        return {
            "text": "Sample Text",
            "x": 100,
            "y": 100,
            "font_size": 24,
            "color": (0, 0, 0),
            "font_path": None,
            "anchor": "mm",
        }
