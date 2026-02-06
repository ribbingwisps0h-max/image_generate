from abc import ABC, abstractmethod
from typing import Dict, Any
from PIL import Image


class BasePlugin(ABC):
    """Базовый класс для всех плагинов генерации изображений"""

    def __init__(self):
        self.name = self.__class__.__name__
        self.description = "Base plugin"
        self.version = "1.0.0"

    @abstractmethod
    def apply(self, image: Image.Image, params: Dict[str, Any]) -> Image.Image:
        """Применить плагин к изображению

        Args:
            image: Исходное изображение
            params: Параметры для плагина

        Returns:
            Модифицированное изображение
        """
        pass

    @abstractmethod
    def get_parameters(self) -> Dict[str, Any]:
        """Получить параметры плагина с настройками по умолчанию

        Returns:
            Словарь с параметрами и их значениями по умолчанию
        """
        pass

    def validate_params(self, params: Dict[str, Any]) -> bool:
        """Валидация параметров

        Args:
            params: Параметры для валидации

        Returns:
            True если параметры валидны, иначе False
        """
        required_params = self.get_parameters()
        for key in required_params:
            if key not in params:
                return False
        return True
