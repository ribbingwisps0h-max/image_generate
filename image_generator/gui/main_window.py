import sys
import os
from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QVBoxLayout,
    QHBoxLayout,
    QWidget,
    QLabel,
    QPushButton,
    QSpinBox,
    QColorDialog,
    QTextEdit,
    QComboBox,
    QSlider,
    QGroupBox,
    QGridLayout,
    QTabWidget,
    QScrollArea,
    QFileDialog,
    QMessageBox,
    QSplitter,
    QProgressBar,
    QStatusBar,
    QMenuBar,
    QMenu,
    QFrame,
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QThread
from PyQt6.QtGui import QPixmap, QImage, QPainter, QIcon, QFont, QColor
from PIL import Image
import numpy as np
from core.image_engine import ImageEngine
from plugins.text_plugin import TextPlugin
from plugins.noise_plugin import NoisePlugin
from plugins.gradient_plugin import GradientPlugin
from plugins.pattern_plugin import PatternPlugin


class ImagePreviewWidget(QFrame):
    """Виджет для предпросмотра изображения"""

    def __init__(self):
        super().__init__()
        self.image = None
        self.setMinimumSize(400, 300)
        self.setFrameStyle(QFrame.Shape.StyledPanel | QFrame.Shadow.Sunken)
        self.setStyleSheet("""
            QFrame {
                background-color: #1e1e1e;
                border: 2px solid #404040;
                border-radius: 8px;
            }
        """)

    def update_image(self, pil_image):
        """Обновить изображение в виджете"""
        self.image = pil_image
        self.update()

    def paintEvent(self, a0):
        """Отрисовать изображение"""
        super().paintEvent(a0)

        if self.image is None:
            painter = QPainter(self)
            painter.setPen(QColor("#606060"))
            font = QFont()
            font.setPointSize(16)
            painter.setFont(font)
            painter.drawText(
                self.rect(), Qt.AlignmentFlag.AlignCenter, "Нет изображения"
            )
            return

        painter = QPainter(self)

        # Масштабировать изображение под размер виджета
        widget_size = self.size()
        image_width, image_height = self.image.size

        scale_x = widget_size.width() / image_width
        scale_y = widget_size.height() / image_height
        scale = min(scale_x, scale_y, 1.0)

        new_width = int(image_width * scale)
        new_height = int(image_height * scale)

        # Конвертировать PIL Image в QImage
        if self.image.mode == "RGB":
            qimage = QImage(
                self.image.tobytes(),
                self.image.width,
                self.image.height,
                self.image.width * 3,
                QImage.Format.Format_RGB888,
            )
        elif self.image.mode == "RGBA":
            qimage = QImage(
                self.image.tobytes(),
                self.image.width,
                self.image.height,
                self.image.width * 4,
                QImage.Format.Format_RGBA8888,
            )
        else:
            qimage = self.image.convert("RGB")
            qimage = QImage(
                qimage.tobytes(),
                qimage.width,
                qimage.height,
                qimage.width * 3,
                QImage.Format.Format_RGB888,
            )

        pixmap = QPixmap.fromImage(qimage)
        scaled_pixmap = pixmap.scaled(
            new_width,
            new_height,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )

        # Центрировать изображение
        x = (widget_size.width() - new_width) // 2
        y = (widget_size.height() - new_height) // 2

        painter.drawPixmap(x, y, scaled_pixmap)


class ControlPanel(QWidget):
    """Панель управления параметрами генерации"""

    image_changed = pyqtSignal()

    def __init__(self, image_engine):
        super().__init__()
        self.image_engine = image_engine
        self.init_ui()

    def init_ui(self):
        """Инициализация интерфейса"""
        layout = QVBoxLayout()

        # Базовые параметры
        basic_group = QGroupBox("Базовые параметры")
        basic_layout = QGridLayout()

        basic_layout.addWidget(QLabel("Ширина:"), 0, 0)
        self.width_spin = QSpinBox()
        self.width_spin.setRange(10, 4000)
        self.width_spin.setValue(800)
        self.width_spin.valueChanged.connect(self.on_basic_params_changed)
        basic_layout.addWidget(self.width_spin, 0, 1)

        basic_layout.addWidget(QLabel("Высота:"), 1, 0)
        self.height_spin = QSpinBox()
        self.height_spin.setRange(10, 4000)
        self.height_spin.setValue(600)
        self.height_spin.valueChanged.connect(self.on_basic_params_changed)
        basic_layout.addWidget(self.height_spin, 1, 1)

        basic_layout.addWidget(QLabel("Цвет фона:"), 2, 0)
        self.bg_color_btn = QPushButton()
        self.bg_color_btn.setObjectName("colorButton")
        self.bg_color_btn.clicked.connect(self.choose_bg_color)
        self.bg_color = (255, 255, 255)
        self.bg_color_btn.setStyleSheet(
            f"background-color: rgb({self.bg_color[0]}, {self.bg_color[1]}, {self.bg_color[2]});"
        )
        basic_layout.addWidget(self.bg_color_btn, 2, 1)

        basic_group.setLayout(basic_layout)
        layout.addWidget(basic_group)

        # Плагины
        plugins_group = QGroupBox("Плагины")
        plugins_layout = QVBoxLayout()

        self.plugin_tabs = QTabWidget()

        # Текстовый плагин
        text_widget = QWidget()
        text_layout = QGridLayout()

        text_layout.addWidget(QLabel("Текст:"), 0, 0)
        self.text_edit = QTextEdit()
        self.text_edit.setMaximumHeight(60)
        self.text_edit.setPlainText("Sample Text")
        self.text_edit.textChanged.connect(self.on_text_params_changed)
        text_layout.addWidget(self.text_edit, 0, 1, 1, 2)

        text_layout.addWidget(QLabel("X:"), 1, 0)
        self.text_x_spin = QSpinBox()
        self.text_x_spin.setRange(0, 4000)
        self.text_x_spin.setValue(400)
        self.text_x_spin.valueChanged.connect(self.on_text_params_changed)
        text_layout.addWidget(self.text_x_spin, 1, 1)

        text_layout.addWidget(QLabel("Y:"), 1, 2)
        self.text_y_spin = QSpinBox()
        self.text_y_spin.setRange(0, 4000)
        self.text_y_spin.setValue(300)
        self.text_y_spin.valueChanged.connect(self.on_text_params_changed)
        text_layout.addWidget(self.text_y_spin, 1, 3)

        text_layout.addWidget(QLabel("Размер шрифта:"), 2, 0)
        self.font_size_spin = QSpinBox()
        self.font_size_spin.setRange(8, 200)
        self.font_size_spin.setValue(24)
        self.font_size_spin.valueChanged.connect(self.on_text_params_changed)
        text_layout.addWidget(self.font_size_spin, 2, 1)

        text_layout.addWidget(QLabel("Цвет текста:"), 2, 2)
        self.text_color_btn = QPushButton()
        self.text_color_btn.setObjectName("colorButton")
        self.text_color_btn.clicked.connect(self.choose_text_color)
        self.text_color = (0, 0, 0)
        self.text_color_btn.setStyleSheet(
            f"background-color: rgb({self.text_color[0]}, {self.text_color[1]}, {self.text_color[2]});"
        )
        text_layout.addWidget(self.text_color_btn, 2, 3)

        text_widget.setLayout(text_layout)
        self.plugin_tabs.addTab(text_widget, "Текст")

        # Плагин шума
        noise_widget = QWidget()
        noise_layout = QGridLayout()

        noise_layout.addWidget(QLabel("Тип шума:"), 0, 0)
        self.noise_type_combo = QComboBox()
        self.noise_type_combo.addItems(["white", "gaussian", "salt_pepper"])
        self.noise_type_combo.currentTextChanged.connect(self.on_noise_params_changed)
        noise_layout.addWidget(self.noise_type_combo, 0, 1)

        noise_layout.addWidget(QLabel("Интенсивность:"), 1, 0)
        self.noise_intensity_slider = QSlider(Qt.Orientation.Horizontal)
        self.noise_intensity_slider.setRange(1, 100)
        self.noise_intensity_slider.setValue(50)
        self.noise_intensity_slider.valueChanged.connect(self.on_noise_params_changed)
        noise_layout.addWidget(self.noise_intensity_slider, 1, 1)

        self.noise_intensity_label = QLabel("50")
        noise_layout.addWidget(self.noise_intensity_label, 1, 2)

        noise_widget.setLayout(noise_layout)
        self.plugin_tabs.addTab(noise_widget, "Шум")

        # Плагин градиентов
        gradient_widget = QWidget()
        gradient_layout = QGridLayout()

        gradient_layout.addWidget(QLabel("Тип:"), 0, 0)
        self.gradient_type_combo = QComboBox()
        self.gradient_type_combo.addItems(["overlay", "replace"])
        self.gradient_type_combo.currentTextChanged.connect(
            self.on_gradient_params_changed
        )
        gradient_layout.addWidget(self.gradient_type_combo, 0, 1)

        gradient_layout.addWidget(QLabel("Направление:"), 1, 0)
        self.gradient_direction_combo = QComboBox()
        self.gradient_direction_combo.addItems(["horizontal", "vertical", "diagonal"])
        self.gradient_direction_combo.currentTextChanged.connect(
            self.on_gradient_params_changed
        )
        gradient_layout.addWidget(self.gradient_direction_combo, 1, 1)

        gradient_layout.addWidget(QLabel("Начальный цвет:"), 2, 0)
        self.gradient_start_btn = QPushButton()
        self.gradient_start_btn.setObjectName("colorButton")
        self.gradient_start_btn.clicked.connect(self.choose_gradient_start_color)
        self.gradient_start_color = (255, 0, 0)
        self.gradient_start_btn.setStyleSheet(
            f"background-color: rgb({self.gradient_start_color[0]}, {self.gradient_start_color[1]}, {self.gradient_start_color[2]});"
        )
        gradient_layout.addWidget(self.gradient_start_btn, 2, 1)

        gradient_layout.addWidget(QLabel("Конечный цвет:"), 2, 2)
        self.gradient_end_btn = QPushButton()
        self.gradient_end_btn.setObjectName("colorButton")
        self.gradient_end_btn.clicked.connect(self.choose_gradient_end_color)
        self.gradient_end_color = (0, 0, 255)
        self.gradient_end_btn.setStyleSheet(
            f"background-color: rgb({self.gradient_end_color[0]}, {self.gradient_end_color[1]}, {self.gradient_end_color[2]});"
        )
        gradient_layout.addWidget(self.gradient_end_btn, 2, 3)

        gradient_widget.setLayout(gradient_layout)
        self.plugin_tabs.addTab(gradient_widget, "Градиент")

        plugins_layout.addWidget(self.plugin_tabs)
        plugins_group.setLayout(plugins_layout)
        layout.addWidget(plugins_group)

        # Кнопки управления
        buttons_layout = QHBoxLayout()

        self.generate_btn = QPushButton("🎨 Сгенерировать")
        self.generate_btn.clicked.connect(self.generate_image)
        self.generate_btn.setMinimumHeight(40)
        buttons_layout.addWidget(self.generate_btn)

        self.clear_btn = QPushButton("🗑️ Очистить")
        self.clear_btn.setObjectName("clearButton")
        self.clear_btn.clicked.connect(self.clear_image)
        self.clear_btn.setMinimumHeight(40)
        buttons_layout.addWidget(self.clear_btn)

        layout.addLayout(buttons_layout)

        self.setLayout(layout)

    def on_basic_params_changed(self):
        """Обработчик изменения базовых параметров"""
        self.image_changed.emit()

    def on_text_params_changed(self):
        """Обработчик изменения параметров текста"""
        self.image_changed.emit()

    def on_noise_params_changed(self):
        """Обработчик изменения параметров шума"""
        self.noise_intensity_label.setText(str(self.noise_intensity_slider.value()))
        self.image_changed.emit()

    def on_gradient_params_changed(self):
        """Обработчик изменения параметров градиента"""
        self.image_changed.emit()

    def choose_bg_color(self):
        """Выбрать цвет фона"""
        color = QColorDialog.getColor()
        if color.isValid():
            self.bg_color = (color.red(), color.green(), color.blue())
            self.bg_color_btn.setStyleSheet(
                f"background-color: rgb({self.bg_color[0]}, {self.bg_color[1]}, {self.bg_color[2]});"
            )
            self.image_changed.emit()

    def choose_text_color(self):
        """Выбрать цвет текста"""
        color = QColorDialog.getColor()
        if color.isValid():
            self.text_color = (color.red(), color.green(), color.blue())
            self.text_color_btn.setStyleSheet(
                f"background-color: rgb({self.text_color[0]}, {self.text_color[1]}, {self.text_color[2]});"
            )
            self.image_changed.emit()

    def choose_gradient_start_color(self):
        """Выбрать начальный цвет градиента"""
        color = QColorDialog.getColor()
        if color.isValid():
            self.gradient_start_color = (color.red(), color.green(), color.blue())
            self.gradient_start_btn.setStyleSheet(
                f"background-color: rgb({self.gradient_start_color[0]}, {self.gradient_start_color[1]}, {self.gradient_start_color[2]});"
            )
            self.image_changed.emit()

    def choose_gradient_end_color(self):
        """Выбрать конечный цвет градиента"""
        color = QColorDialog.getColor()
        if color.isValid():
            self.gradient_end_color = (color.red(), color.green(), color.blue())
            self.gradient_end_btn.setStyleSheet(
                f"background-color: rgb({self.gradient_end_color[0]}, {self.gradient_end_color[1]}, {self.gradient_end_color[2]});"
            )
            self.image_changed.emit()

    def generate_image(self):
        """Сгенерировать изображение"""
        self.image_changed.emit()

    def clear_image(self):
        """Очистить изображение"""
        self.image_engine.current_image = None
        self.image_changed.emit()


class MainWindow(QMainWindow):
    """Главное окно приложения"""

    def __init__(self):
        super().__init__()
        self.image_engine = ImageEngine()
        self.init_plugins()
        self.init_ui()

    def init_plugins(self):
        """Инициализация плагинов"""
        self.image_engine.plugin_manager.register_plugin(TextPlugin())
        self.image_engine.plugin_manager.register_plugin(NoisePlugin())
        self.image_engine.plugin_manager.register_plugin(GradientPlugin())
        self.image_engine.plugin_manager.register_plugin(PatternPlugin())

    def init_ui(self):
        """Инициализация интерфейса"""
        self.setWindowTitle("🎨 Генератор изображений-заглушек")
        self.setGeometry(100, 100, 1400, 900)

        # Применяем стили
        self.apply_styles()

        # Центральный виджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Основной layout
        main_layout = QHBoxLayout()

        # Разделитель
        splitter = QSplitter(Qt.Orientation.Horizontal)

        # Панель управления
        self.control_panel = ControlPanel(self.image_engine)
        self.control_panel.setMaximumWidth(500)
        self.control_panel.image_changed.connect(self.update_preview)
        splitter.addWidget(self.control_panel)

        # Панель предпросмотра
        self.preview_widget = ImagePreviewWidget()
        splitter.addWidget(self.preview_widget)

        splitter.setSizes([500, 900])
        main_layout.addWidget(splitter)

        central_widget.setLayout(main_layout)

        # Меню
        self.create_menu()

        # Статусбар
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("✨ Готов к работе")

    def apply_styles(self):
        """Применить стили из файла"""
        try:
            with open("resources/styles.qss", "r", encoding="utf-8") as f:
                self.setStyleSheet(f.read())
        except FileNotFoundError:
            # Если файл не найден, применяем базовые стили
            self.setStyleSheet("""
                QMainWindow {
                    background-color: #2b2b2b;
                }
                QWidget {
                    background-color: #2b2b2b;
                    color: #ffffff;
                    font-family: 'SF Pro Display', 'Segoe UI', Arial, sans-serif;
                }
                QPushButton {
                    background-color: #007aff;
                    color: #ffffff;
                    border: none;
                    border-radius: 6px;
                    padding: 8px 16px;
                    font-weight: 500;
                }
                QPushButton:hover {
                    background-color: #0056cc;
                }
                QPushButton#clearButton {
                    background-color: #ff3b30;
                }
                QPushButton#clearButton:hover {
                    background-color: #d93225;
                }
                QGroupBox {
                    font-weight: 600;
                    color: #ffffff;
                    border: 2px solid #404040;
                    border-radius: 8px;
                    margin-top: 8px;
                    padding-top: 16px;
                    background-color: #333333;
                }
                QSpinBox, QLineEdit, QTextEdit, QComboBox {
                    background-color: #404040;
                    border: 1px solid #606060;
                    border-radius: 6px;
                    padding: 6px 12px;
                    color: #ffffff;
                }
                QSpinBox:focus, QLineEdit:focus, QTextEdit:focus, QComboBox:focus {
                    border-color: #007aff;
                    background-color: #4a4a4a;
                }
                QGroupBox::title {
                    subcontrol-origin: margin;
                    left: 12px;
                    padding: 4px 8px;
                    background-color: #007aff;
                    border-radius: 4px;
                    color: #ffffff;
                }
                QTabWidget::pane {
                    border: 1px solid #404040;
                    background-color: #333333;
                    border-radius: 8px;
                    top: -2px;
                }
                QTabBar::tab {
                    background-color: #404040;
                    color: #ffffff;
                    border: none;
                    padding: 8px 16px;
                    margin-right: 4px;
                    border-top-left-radius: 6px;
                    border-top-right-radius: 6px;
                    font-weight: 500;
                }
                QTabBar::tab:selected {
                    background-color: #007aff;
                }
                QTabBar::tab:hover:!selected {
                    background-color: #4a4a4a;
                }
            """)

    def create_menu(self):
        """Создать меню"""
        menubar = self.menuBar()

        # Файл
        file_menu = menubar.addMenu("📁 Файл")

        save_action = file_menu.addAction("💾 Сохранить изображение")
        save_action.triggered.connect(self.save_image)

        file_menu.addSeparator()

        exit_action = file_menu.addAction("🚪 Выход")
        exit_action.triggered.connect(self.close)

        # Инструменты
        tools_menu = menubar.addMenu("🛠️ Инструменты")

        generate_action = tools_menu.addAction("🎨 Сгенерировать")
        generate_action.triggered.connect(self.update_preview)

        clear_action = tools_menu.addAction("🗑️ Очистить")
        clear_action.triggered.connect(self.clear_preview)

    def update_preview(self):
        """Обновить предпросмотр изображения"""
        try:
            # Создать базовое изображение
            self.image_engine.create_blank_image(
                self.control_panel.width_spin.value(),
                self.control_panel.height_spin.value(),
                self.control_panel.bg_color,
            )

            # Применить плагины на основе активных вкладок
            current_tab = self.control_panel.plugin_tabs.currentIndex()

            if current_tab == 0:  # Текст
                params = {
                    "text": self.control_panel.text_edit.toPlainText(),
                    "x": self.control_panel.text_x_spin.value(),
                    "y": self.control_panel.text_y_spin.value(),
                    "font_size": self.control_panel.font_size_spin.value(),
                    "color": self.control_panel.text_color,
                }
                self.image_engine.apply_plugin("TextPlugin", params)

            elif current_tab == 1:  # Шум
                params = {
                    "noise_type": self.control_panel.noise_type_combo.currentText(),
                    "intensity": self.control_panel.noise_intensity_slider.value(),
                }
                self.image_engine.apply_plugin("NoisePlugin", params)

            elif current_tab == 2:  # Градиент
                params = {
                    "gradient_type": self.control_panel.gradient_type_combo.currentText(),
                    "direction": self.control_panel.gradient_direction_combo.currentText(),
                    "start_color": self.control_panel.gradient_start_color,
                    "end_color": self.control_panel.gradient_end_color,
                }
                self.image_engine.apply_plugin("GradientPlugin", params)

            # Обновить предпросмотр
            image = self.image_engine.get_current_image()
            if image:
                self.preview_widget.update_image(image)
                self.status_bar.showMessage(
                    f"🎉 Изображение сгенерировано: {image.width}x{image.height}"
                )

        except Exception as e:
            self.status_bar.showMessage(f"❌ Ошибка: {str(e)}")

    def clear_preview(self):
        """Очистить предпросмотр"""
        self.control_panel.clear_image()
        self.preview_widget.update_image(None)
        self.status_bar.showMessage("🗑️ Изображение очищено")

    def save_image(self):
        """Сохранить изображение"""
        image = self.image_engine.get_current_image()
        if not image:
            QMessageBox.warning(self, "⚠️ Внимание", "Нет изображения для сохранения")
            return

        filename, _ = QFileDialog.getSaveFileName(
            self,
            "💾 Сохранить изображение",
            "",
            "PNG Files (*.png);;JPEG Files (*.jpg);;All Files (*)",
        )

        if filename:
            try:
                # Убедимся что директория существует
                import os

                dir_path = os.path.dirname(filename)
                if dir_path and not os.path.exists(dir_path):
                    os.makedirs(dir_path, exist_ok=True)

                # Определяем формат из расширения
                if filename.lower().endswith(".jpg") or filename.lower().endswith(
                    ".jpeg"
                ):
                    format_name = "JPEG"
                elif filename.lower().endswith(".png"):
                    format_name = "PNG"
                else:
                    format_name = "PNG"

                success = self.image_engine.save_image(filename, format_name)

                if success:
                    self.status_bar.showMessage(f"💾 Изображение сохранено: {filename}")
                    QMessageBox.information(
                        self, "🎉 Успех", f"Изображение успешно сохранено:\n{filename}"
                    )
                else:
                    QMessageBox.critical(
                        self, "❌ Ошибка", "Не удалось сохранить изображение"
                    )
            except Exception as e:
                self.status_bar.showMessage(f"❌ Ошибка сохранения: {str(e)}")
                QMessageBox.critical(
                    self,
                    "❌ Ошибка сохранения",
                    f"Произошла ошибка при сохранении:\n{str(e)}",
                )


def main():
    """Главная функция"""
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
