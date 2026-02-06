#!/usr/bin/env python3

"""
Демо-скрипт генерации красивых изображений-заглушек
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


def create_demo_images():
    """Создать демо-изображения"""
    print("🎨 Создание демо-изображений....")

    engine = ImageEngine()

    # Регистрируем плагины
    engine.plugin_manager.register_plugin(TextPlugin())
    engine.plugin_manager.register_plugin(NoisePlugin())
    engine.plugin_manager.register_plugin(GradientPlugin())
    engine.plugin_manager.register_plugin(PatternPlugin())

    # Демо 1: Текст на градиентном фоне
    print("1. Создание текста на градиентном фоне...")
    engine.create_blank_image(800, 400, (255, 255, 255))

    # Градиентный фон
    gradient_params = {
        "gradient_type": "replace",
        "direction": "diagonal",
        "start_color": (66, 134, 244),  # Синий
        "end_color": (219, 39, 119),  # Розовый
    }
    engine.apply_plugin("GradientPlugin", gradient_params)

    # Текст
    text_params = {
        "text": "DEMO IMAGE",
        "x": 400,
        "y": 200,
        "font_size": 48,
        "color": (255, 255, 255),
    }
    engine.apply_plugin("TextPlugin", text_params)

    engine.save_image("demo_1_text_gradient.png")

    # Демо 2: Шумовое изображение с паттерном
    print("2. Создание шумового изображения с паттерном...")
    engine.create_blank_image(600, 400, (200, 200, 200))

    # Шум
    noise_params = {"noise_type": "gaussian", "intensity": 20}
    engine.apply_plugin("NoisePlugin", noise_params)

    # Паттерн сетки
    pattern_params = {"pattern_type": "hexagon", "color": (100, 100, 100), "size": 20}
    engine.apply_plugin("PatternPlugin", pattern_params)

    engine.save_image("demo_2_noise_pattern.png")

    # Демо 3: Минималистичный градиент
    print("3. Создание минималистичного градиента...")
    gradient = engine.create_gradient(
        400, 600, (237, 100, 166), (144, 19, 254), "vertical"
    )
    engine.current_image = gradient
    engine.save_image("demo_3_minimal_gradient.png")

    # Демо 4: Паттерн с текстом
    print("4. Создание паттерна с текстом...")
    engine.create_blank_image(500, 500, (255, 255, 255))

    # Круговой паттерн
    circle_params = {
        "pattern_type": "circles",
        "color": (52, 211, 153),
        "size": 5,
        "spacing": 15,
    }
    engine.apply_plugin("PatternPlugin", circle_params)

    # Текст
    text_params = {
        "text": "PATTERN",
        "x": 250,
        "y": 250,
        "font_size": 36,
        "color": (0, 0, 0),
    }
    engine.apply_plugin("TextPlugin", text_params)

    engine.save_image("demo_4_pattern_text.png")

    # Демо 5: Радужный градиент с шумом
    print("5. Создание радужного градиента с шумом...")
    engine.create_blank_image(800, 300, (255, 255, 255))

    # Горизонтальный градиент
    gradient_params = {
        "gradient_type": "overlay",
        "direction": "horizontal",
        "start_color": (255, 0, 0),
        "end_color": (0, 255, 255),
    }
    engine.apply_plugin("GradientPlugin", gradient_params)

    # Легкий шум
    noise_params = {"noise_type": "white", "intensity": 5}
    engine.apply_plugin("NoisePlugin", noise_params)

    engine.save_image("demo_5_rainbow_noise.png")

    print("\n✅ Все демо-изображения созданы!")
    print("📁 Сгенерированные файлы:")

    files = [
        "demo_1_text_gradient.png",
        "demo_2_noise_pattern.png",
        "demo_3_minimal_gradient.png",
        "demo_4_pattern_text.png",
        "demo_5_rainbow_noise.png",
    ]

    for file in files:
        if os.path.exists(file):
            size = os.path.getsize(file)
            print(f"  📄 {file} ({size:,} bytes)")


if __name__ == "__main__":
    try:
        create_demo_images()
        print("\n🚀 Запустите GUI приложение:")
        print("python main.py")
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        import traceback

        traceback.print_exc()
