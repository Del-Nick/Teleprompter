from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QShortcut, QKeySequence, QFontDatabase
from PySide6.QtWidgets import QMainWindow, QTextEdit, QApplication

from constants import GEOMETRIA_REGULAR_PATH


class ZoomTextEdit(QTextEdit):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._zoom_steps = 0

    def wheelEvent(self, e):
        if QApplication.keyboardModifiers() & Qt.ControlModifier:
            steps = e.angleDelta().y() // 120
            if steps > 0:
                self.zoomIn(steps)
            elif steps < 0:
                self.zoomOut(-steps)
            self._zoom_steps += steps
            e.accept()
        else:
            super().wheelEvent(e)

    def resetZoom(self):
        if self._zoom_steps > 0:
            self.zoomOut(self._zoom_steps)
        elif self._zoom_steps < 0:
            self.zoomIn(-self._zoom_steps)
        self._zoom_steps = 0


class TextEditor(QMainWindow):
    def __init__(self, text=''):
        super().__init__()
        self.text = text
        self.textEdit = None
        self._initUI()

    def _initUI(self):
        family = self._load_font(GEOMETRIA_REGULAR_PATH)

        self.textEdit = ZoomTextEdit()
        self.setCentralWidget(self.textEdit)
        self.textEdit.setPlainText(self.text)

        font = QFont()
        if family:
            font.setFamily(family)
        else:
            font.setFamily("Arial")
        font.setPointSize(20)
        self.textEdit.setFont(font)

        QShortcut(QKeySequence.ZoomIn,  self.textEdit, activated=lambda: self.textEdit.zoomIn(1))
        QShortcut(QKeySequence.ZoomOut, self.textEdit, activated=lambda: self.textEdit.zoomOut(1))
        QShortcut(QKeySequence("Ctrl+0"), self.textEdit, activated=self.textEdit.resetZoom)

        self.setGeometry(100, 100, 800, 600)
        self.setWindowTitle('Text Editor')

    def _load_font(self, path: str) -> str | None:
        try:
            fid = QFontDatabase.addApplicationFont(path)
            if fid != -1:
                families = QFontDatabase.applicationFontFamilies(fid)
                if families:
                    return families[0]
        except Exception:
            pass
        return None

    def keyPressEvent(self, e):
        if e.key() == Qt.Key_Escape:
            self.close()
        else:
            super().keyPressEvent(e)