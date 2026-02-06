from typing import Dict, List, Any, Type
import os
import importlib
import importlib.util
import inspect
from typing import Optional
from .base_plugin import BasePlugin


class PluginManager:
    """Менеджер плагинов для динамической загрузки и управления"""

    def __init__(self):
        self.plugins: Dict[str, BasePlugin] = {}
        self.plugin_classes: Dict[str, Type[BasePlugin]] = {}

    def load_plugins_from_directory(self, plugin_dir: str) -> None:
        """Загрузить все плагины из указанной директории"""
        if not os.path.exists(plugin_dir):
            return

        for filename in os.listdir(plugin_dir):
            if filename.endswith(".py") and not filename.startswith("__"):
                module_name = filename[:-3]
                try:
                    spec = importlib.util.spec_from_file_location(
                        module_name, os.path.join(plugin_dir, filename)
                    )
                    if spec is None:
                        continue
                    module = importlib.util.module_from_spec(spec)
                    if spec.loader is None:
                        continue
                    spec.loader.exec_module(module)

                    for name, obj in inspect.getmembers(module):
                        if (
                            inspect.isclass(obj)
                            and issubclass(obj, BasePlugin)
                            and obj != BasePlugin
                        ):
                            plugin_instance = obj()
                            self.register_plugin(plugin_instance)

                except Exception as e:
                    print(f"Ошибка загрузки плагина {module_name}: {e}")

    def register_plugin(self, plugin: BasePlugin) -> None:
        """Зарегистрировать плагин"""
        self.plugins[plugin.name] = plugin
        self.plugin_classes[plugin.name] = plugin.__class__

    def get_plugin(self, name: str) -> Optional[BasePlugin]:
        """Получить плагин по имени"""
        return self.plugins.get(name)

    def get_all_plugins(self) -> List[BasePlugin]:
        """Получить список всех зарегистрированных плагинов"""
        return list(self.plugins.values())

    def get_plugin_info(self) -> List[Dict[str, str]]:
        """Получить информацию о всех плагинах"""
        info = []
        for plugin in self.plugins.values():
            info.append(
                {
                    "name": plugin.name,
                    "description": plugin.description,
                    "version": plugin.version,
                    "parameters": list(plugin.get_parameters().keys()),
                }
            )
        return info
