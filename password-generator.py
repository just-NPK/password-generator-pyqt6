import sys
import random
import string

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QGridLayout,
    QLabel, QLineEdit, QPushButton, QCheckBox, QSlider, QMessageBox
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QFont, QClipboard

class PasswordGeneratorApp(QMainWindow):
    def __init__(self):
        super().__init__()

        # --- Переменные состояния ---
        self.length = 12
        self.use_uppercase = True
        self.use_lowercase = True
        self.use_digits = True
        self.use_symbols = False

        # --- Определение тем в формате QSS (Qt Style Sheets) ---
        self.light_theme = """
            QMainWindow {
                background-color: #f0f0f0;
            }
            QWidget {
                background-color: #f0f0f0;
                color: #000000;
                font-family: Arial, Helvetica, sans-serif;
            }
            QLineEdit {
                background-color: #ffffff;
                border: 1px solid #ccc;
                padding: 5px;
                font-size: 14px;
            }
            QPushButton {
                background-color: #e0e0e0;
                border: 1px solid #adadad;
                padding: 8px;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #d5d5d5;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
            }
            QCheckBox::indicator:unchecked {
                border: 1px solid #555;
                background-color: #fff;
            }
            QCheckBox::indicator:checked {
                border: 1px solid #555;
                background-color: #0078d4;
            }
        """

        self.dark_theme = """
            QMainWindow {
                background-color: #2b2b2b;
            }
            QWidget {
                background-color: #2b2b2b;
                color: #ffffff;
                font-family: Arial, Helvetica, sans-serif;
            }
            QLineEdit {
                background-color: #404040;
                border: 1px solid #555;
                padding: 5px;
                font-size: 14px;
            }
            QPushButton {
                background-color: #404040;
                border: 1px solid #555;
                padding: 8px;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #505050;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
            }
            QCheckBox::indicator:unchecked {
                border: 1px solid #888;
                background-color: #404040;
            }
            QCheckBox::indicator:checked {
                border: 1px solid #888;
                background-color: #0078d4;
            }
        """
        
        # --- Настройка главного окна ---
        self.setWindowTitle("Генератор Паролей")
        self.setFixedSize(QSize(450, 520))

        # --- Создание интерфейса ---
        self.initUI()

        # --- Начальные настройки ---
        self.center_window()
        self.apply_theme('light')
        self.generate_password()

    def initUI(self):
        # Создаем центральный виджет и основной layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        # Добавляем "пружины" сверху и снизу для вертикального центрирования
        main_layout.addStretch()
        
        # Создаем сеточный layout для элементов управления
        grid_layout = QGridLayout()
        main_layout.addLayout(grid_layout)
        main_layout.addStretch()

        # --- Верхняя панель с заголовком и переключателем темы ---
        title_label = QLabel("Генератор Паролей")
        title_font = QFont("Helvetica", 16)
        title_label.setFont(title_font)
        grid_layout.addWidget(title_label, 0, 0, 1, 2, Qt.AlignmentFlag.AlignLeft)

        self.theme_checkbox = QCheckBox("Темная тема")
        self.theme_checkbox.stateChanged.connect(self.toggle_theme)
        grid_layout.addWidget(self.theme_checkbox, 0, 0, 1, 2, Qt.AlignmentFlag.AlignRight)

        # --- Поле для вывода пароля ---
        self.password_line_edit = QLineEdit()
        self.password_line_edit.setReadOnly(True)
        self.password_line_edit.setAlignment(Qt.AlignmentFlag.AlignCenter)
        password_font = QFont("Courier", 14)
        self.password_line_edit.setFont(password_font)
        grid_layout.addWidget(self.password_line_edit, 1, 0, 1, 2)

        # --- Кнопка "Копировать" ---
        copy_button = QPushButton("Копировать")
        copy_button.clicked.connect(self.copy_to_clipboard)
        grid_layout.addWidget(copy_button, 2, 0, 1, 2)

        # --- Настройки ---
        options_label = QLabel("Настройки:")
        options_font = QFont("Helvetica", 12)
        options_label.setFont(options_font)
        grid_layout.addWidget(options_label, 3, 0, 1, 2, Qt.AlignmentFlag.AlignLeft)

        # --- Длина пароля ---
        length_label = QLabel("Длина:")
        grid_layout.addWidget(length_label, 4, 0, Qt.AlignmentFlag.AlignLeft)
        
        self.length_value_label = QLabel(str(self.length))
        grid_layout.addWidget(self.length_value_label, 4, 1, Qt.AlignmentFlag.AlignRight)

        self.length_slider = QSlider(Qt.Orientation.Horizontal)
        self.length_slider.setRange(4, 128)
        self.length_slider.setValue(self.length)
        self.length_slider.valueChanged.connect(self.update_length_label)
        grid_layout.addWidget(self.length_slider, 5, 0, 1, 2)

        # --- Чекбоксы ---
        self.uppercase_check = QCheckBox("Прописные (A-Z)")
        self.uppercase_check.setChecked(self.use_uppercase)
        grid_layout.addWidget(self.uppercase_check, 6, 0, 1, 2)

        self.lowercase_check = QCheckBox("Строчные (a-z)")
        self.lowercase_check.setChecked(self.use_lowercase)
        grid_layout.addWidget(self.lowercase_check, 7, 0, 1, 2)

        self.digits_check = QCheckBox("Цифры (0-9)")
        self.digits_check.setChecked(self.use_digits)
        grid_layout.addWidget(self.digits_check, 8, 0, 1, 2)

        self.symbols_check = QCheckBox("Символы (!@#$...)")
        self.symbols_check.setChecked(self.use_symbols)
        grid_layout.addWidget(self.symbols_check, 9, 0, 1, 2)

        # --- Кнопка "Сгенерировать" ---
        generate_button = QPushButton("Сгенерировать пароль")
        generate_button.clicked.connect(self.generate_password)
        grid_layout.addWidget(generate_button, 10, 0, 1, 2)

    def center_window(self):
        """Центрирует окно приложения на экране."""
        qr = self.frameGeometry()
        cp = self.screen().availableGeometry().center()
        qr.moveCenter(cp)
        self.move(qr.topLeft())

    def toggle_theme(self, state):
        """Переключает тему."""
        if state == 2: # 2 - это Checked
            self.apply_theme('dark')
        else:
            self.apply_theme('light')

    def apply_theme(self, theme_name):
        """Применяет QSS-стиль ко всему приложению."""
        if theme_name == 'dark':
            self.setStyleSheet(self.dark_theme)
        else:
            self.setStyleSheet(self.light_theme)

    def update_length_label(self, value):
        """Обновляет метку длины при движении ползунка."""
        self.length = value
        self.length_value_label.setText(str(value))

    def generate_password(self):
        """Генерирует пароль на основе настроек."""
        self.use_uppercase = self.uppercase_check.isChecked()
        self.use_lowercase = self.lowercase_check.isChecked()
        self.use_digits = self.digits_check.isChecked()
        self.use_symbols = self.symbols_check.isChecked()

        character_pool = ''
        if self.use_uppercase:
            character_pool += string.ascii_uppercase
        if self.use_lowercase:
            character_pool += string.ascii_lowercase
        if self.use_digits:
            character_pool += string.digits
        if self.use_symbols:
            character_pool += string.punctuation

        if not character_pool:
            character_pool = string.ascii_lowercase
            self.lowercase_check.setChecked(True)

        password = ''.join(random.choices(character_pool, k=self.length))
        self.password_line_edit.setText(password)

    def copy_to_clipboard(self):
        """Копирует пароль в буфер обмена."""
        password = self.password_line_edit.text()
        if password:
            clipboard = QApplication.clipboard()
            clipboard.setText(password)
            QMessageBox.information(self, "Успех", "Пароль скопирован в буфер обмена!")
        else:
            QMessageBox.warning(self, "Внимание", "Пароль еще не сгенерирован.")

if __name__ == '__main__':
    app = QApplication(sys.argv)
    ex = PasswordGeneratorApp()
    ex.show()
    sys.exit(app.exec())