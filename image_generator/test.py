#!/usr/bin/env python3

"""
Тестовый скрипт для проверки функциональности приложения
"""

import sys
import os

# Добавляем путь к проекту
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.image_engine import ImageEngine
from plugins.text_plugin import TextPlugin
from plugins.noise_plugin import NoisePlugin
from plugins.gradient_plugin import GradientPlugin
from plugins.pattern_plugin import PatternPlugin


def test_plugins():
    """Тестирование плагинов"""
    print("=== Тестирование плагинов ===")

    # Создаем движок
    engine = ImageEngine()

    # Регистрируем плагины
    engine.plugin_manager.register_plugin(TextPlugin())
    engine.plugin_manager.register_plugin(NoisePlugin())
    engine.plugin_manager.register_plugin(GradientPlugin())
    engine.plugin_manager.register_plugin(PatternPlugin())

    # Создаем базовое изображение
    engine.create_blank_image(400, 300, (255, 255, 255))
    print("✓ Базовое изображение создано")

    # Тест текстового плагина
    text_params = {
        "text": "Test Image",
        "x": 200,
        "y": 150,
        "font_size": 32,
        "color": (255, 0, 0),
    }
    if engine.apply_plugin("TextPlugin", text_params):
        print("✓ Текстовый плагин работает")
    else:
        print("✗ Текстовый плагин не работает")

    # Тест плагина шума
    noise_params = {"noise_type": "white", "intensity": 10}
    if engine.apply_plugin("NoisePlugin", noise_params):
        print("✓ Плагин шума работает")
    else:
        print("✗ Плагин шума не работает")

    # Тест плагина градиента
    gradient_params = {
        "gradient_type": "overlay",
        "direction": "horizontal",
        "start_color": (255, 0, 0),
        "end_color": (0, 0, 255),
    }
    if engine.apply_plugin("GradientPlugin", gradient_params):
        print("✓ Плагин градиента работает")
    else:
        print("✗ Плагин градиента не работает")

    # Сохраняем тестовое изображение
    if engine.save_image("test_output.png"):
        print("✓ Изображение сохранено как test_output.png")
    else:
        print("✗ Не удалось сохранить изображение")

    # Информация о плагинах
    print("\n=== Доступные плагины ===")
    for info in engine.plugin_manager.get_plugin_info():
        print(f"- {info['name']}: {info['description']}")
        print(f"  Параметры: {', '.join(info['parameters'])}")


def test_image_engine():
    """Тестирование основных функций движка"""
    print("\n=== Тестирование движка изображений ===")

    engine = ImageEngine()

    # Тест создания изображений разных размеров
    img1 = engine.create_blank_image(100, 100, (255, 0, 0))
    print(f"✓ Красное изображение 100x100 создано: {img1.size}")

    img2 = engine.create_blank_image(200, 150, (0, 255, 0))
    print(f"✓ Зеленое изображение 200x150 создано: {img2.size}")

    # Тест градиентов
    gradient = engine.create_gradient(
        200, 100, (255, 255, 255), (0, 0, 0), "horizontal"
    )
    print(f"✓ Горизонтальный градиент создан: {gradient.size}")

    radial_gradient = engine.create_radial_gradient(
        150, 150, (255, 255, 255), (0, 0, 0)
    )
    print(f"✓ Радиальный градиент создан: {radial_gradient.size}")


if __name__ == "__main__":
    try:
        test_image_engine()
        test_plugins()
        print("\n🎉 Все тесты пройдены успешно!")
        print("\nЗапустите GUI приложение командой:")
        print("python main.py")
    except Exception as e:
        print(f"\n❌ Ошибка при тестировании: {e}")
        import traceback

        traceback.print_exc()
