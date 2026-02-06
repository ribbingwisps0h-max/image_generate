#!/usr/bin/env python3

"""
Отладка проблем с плагинами
"""

import sys
import os

# Добавляем путь к проекту
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.image_engine import ImageEngine
from plugins.text_plugin import TextPlugin
from plugins.gradient_plugin import GradientPlugin


def debug_text_plugin():
    """Отладка текстового плагина"""
    print("=== Отладка текстового плагина ===")

    engine = ImageEngine()
    engine.plugin_manager.register_plugin(TextPlugin())

    # Создаем тестовое изображение
    engine.create_blank_image(400, 200, (255, 255, 255))

    # Тестируем с минимальными параметрами
    print("Тест 1: Минимальные параметры")
    params1 = {"text": "Hello World", "x": 100, "y": 100}

    plugin = engine.plugin_manager.get_plugin("TextPlugin")
    if plugin:
        print(f"Плагин найден: {plugin.name}")
        print(f"Параметры по умолчанию: {plugin.get_parameters()}")
        print(f"Валидация: {plugin.validate_params(params1)}")

        try:
            result = plugin.apply(engine.current_image, params1)
            print("✓ Применение успешно")

            # Сохраняем результат
            engine.current_image = result
            if engine.save_image("debug_text.png"):
                print("✓ Сохранено как debug_text.png")

        except Exception as e:
            print(f"✗ Ошибка: {e}")
            import traceback

            traceback.print_exc()
    else:
        print("✗ Плагин не найден")


def debug_gradient_plugin():
    """Отладка градиентного плагина"""
    print("\n=== Отладка градиентного плагина ===")

    engine = ImageEngine()
    engine.plugin_manager.register_plugin(GradientPlugin())

    # Создаем тестовое изображение
    engine.create_blank_image(300, 200, (255, 255, 255))

    # Тестируем с минимальными параметрами
    print("Тест 1: Минимальные параметры")
    params1 = {"start_color": (255, 0, 0), "end_color": (0, 0, 255)}

    plugin = engine.plugin_manager.get_plugin("GradientPlugin")
    if plugin:
        print(f"Плагин найден: {plugin.name}")
        print(f"Параметры по умолчанию: {plugin.get_parameters()}")
        print(f"Валидация: {plugin.validate_params(params1)}")

        try:
            result = plugin.apply(engine.current_image, params1)
            print("✓ Применение успешно")

            # Сохраняем результат
            engine.current_image = result
            if engine.save_image("debug_gradient.png"):
                print("✓ Сохранено как debug_gradient.png")

        except Exception as e:
            print(f"✗ Ошибка: {e}")
            import traceback

            traceback.print_exc()
    else:
        print("✗ Плагин не найден")


if __name__ == "__main__":
    debug_text_plugin()
    debug_gradient_plugin()
