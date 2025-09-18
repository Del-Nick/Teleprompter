from PySide6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QGridLayout, QScrollArea,
    QFrame, QPushButton, QHBoxLayout, QSizePolicy
)
from PySide6.QtGui import QFont
from PySide6.QtCore import Qt


def _hline():
    line = QFrame()
    line.setFrameShape(QFrame.HLine)
    line.setFrameShadow(QFrame.Sunken)
    return line


def _title(text: str) -> QLabel:
    lbl = QLabel(text)
    f = QFont()
    f.setPointSize(16)
    f.setWeight(QFont.DemiBold)
    lbl.setFont(f)
    return lbl


def _keycap(text: str) -> QLabel:
    """Small 'key' label."""
    lbl = QLabel(text)
    lbl.setAlignment(Qt.AlignCenter)
    lbl.setSizePolicy(QSizePolicy.Minimum, QSizePolicy.Fixed)
    lbl.setStyleSheet("""
        QLabel {
            padding: 3px 6px;
            border: 1px solid #555;
            border-radius: 6px;
            background: #2b2b2b;
            color: #ddd;
            font-weight: 600;
        }
    """)
    return lbl


def _row(grid: QGridLayout, row: int, keys: str, desc: str):
    keys_widget = QWidget()
    keys_layout = QHBoxLayout(keys_widget)
    keys_layout.setContentsMargins(0, 0, 0, 0)
    keys_layout.setSpacing(6)

    # Разбиваем по "/" чтобы можно было писать "A / B"
    for chunk in [s.strip() for s in keys.split("/")]:
        keys_layout.addWidget(_keycap(chunk))
        # добавим разделитель " / " между капсами
        if chunk != [s.strip() for s in keys.split("/")][-1]:
            sep = QLabel(" / ")
            sep.setStyleSheet("color:#888;")
            keys_layout.addWidget(sep)

    grid.addWidget(keys_widget, row, 0, alignment=Qt.AlignLeft)

    desc_lbl = QLabel(desc)
    desc_lbl.setWordWrap(True)
    grid.addWidget(desc_lbl, row, 1)


class HelpWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Справка по управлению")
        self.setFixedSize(700, 500)
        self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint)

        # Корневой лэйаут
        root = QVBoxLayout(self)
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(10)

        # Прокручиваемая область (на случай маленьких экранов)
        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setSpacing(10)

        # --- Раздел: Управление телесуфлёром
        content_layout.addWidget(_title("Управление телесуфлёром"))
        grid = QGridLayout()
        grid.setHorizontalSpacing(18)
        grid.setVerticalSpacing(8)
        grid.setColumnStretch(1, 1)

        _row(grid, 0, "Пробел", "Пауза / Возобновить и переключение полноэкранного режима")
        _row(grid, 1, "Esc", "Выход из приложения")
        content_layout.addLayout(grid)
        content_layout.addWidget(_hline())

        # --- Раздел: Настройка параметров
        content_layout.addWidget(_title("Настройка параметров"))
        grid2 = QGridLayout()
        grid2.setHorizontalSpacing(18)
        grid2.setVerticalSpacing(8)
        grid2.setColumnStretch(1, 1)

        _row(grid2, 0, "Стрелка → / ←", "Увеличить / уменьшить скорость прокрутки")
        _row(grid2, 1, "+ / −", "Увеличить / уменьшить размер шрифта")
        _row(grid2, 2, "< / >", "Увеличить / уменьшить межстрочный интервал")
        _row(grid2, 3, "Стрелка ↑ / ↓", "Сдвинуть текст по вертикали")
        content_layout.addLayout(grid2)
        content_layout.addWidget(_hline())

        # --- Раздел: Прочее
        content_layout.addWidget(_title("Прочее"))
        grid3 = QGridLayout()
        grid3.setHorizontalSpacing(18)
        grid3.setVerticalSpacing(8)
        grid3.setColumnStretch(1, 1)

        _row(grid3, 0, "` / ё", "Показать / скрыть статистику")
        _row(grid3, 1, "H", "Показать это окно справки")
        content_layout.addLayout(grid3)

        # Низ: кнопка закрытия
        footer = QHBoxLayout()
        footer.addStretch(1)
        close_btn = QPushButton("Закрыть (Esc)")
        close_btn.clicked.connect(self.close)
        footer.addWidget(close_btn)
        content_layout.addLayout(footer)

        # Сборка скролла
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(content)
        root.addWidget(scroll)

        # Небольшой общий стиль
        self.setStyleSheet("""
            QWidget { color: #e6e6e6; background: #1d1f21; }
            QFrame { color: #666; }
            QLabel { font-size: 14px; }
            QPushButton {
                padding: 6px 12px;
                border: 1px solid #555;
                border-radius: 6px;
                background: #2f3235;
            }
            QPushButton:hover { background: #3a3e42; }
            QPushButton:pressed { background: #4a4f55; }
        """)

    # Закрытие по Esc (чтобы не мучиться с мышкой)
    def keyPressEvent(self, e):
        if e.key() == Qt.Key_Escape:
            self.close()
