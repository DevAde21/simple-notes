from PySide6.QtWidgets import QFrame, QHBoxLayout, QPushButton, QComboBox
from PySide6.QtCore import Qt, QSize

class FloatingToolbar(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("FloatingToolbar")
        self.setWindowFlags(Qt.ToolTip | Qt.FramelessWindowHint)
        self.hide()
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(2)

        self.btn_bold = self._create_btn("B")
        self.btn_italic = self._create_btn("I")
        self.btn_under = self._create_btn("U")
        self.btn_check = self._create_btn("☑")
        
        self.font_size = QComboBox()
        self.font_size.addItems(["12", "14", "16", "20", "24", "32"])
        self.font_size.setCurrentText("16")
        self.font_size.setFixedWidth(50)
        self.font_size.setStyleSheet("background: #3f3f3f; color: white; border: none;")

        layout.addWidget(self.btn_bold)
        layout.addWidget(self.btn_italic)
        layout.addWidget(self.btn_under)
        layout.addWidget(self.btn_check)
        layout.addWidget(self.font_size)

    def _create_btn(self, text):
        btn = QPushButton(text)
        btn.setObjectName("ToolbarBtn")
        btn.setFixedSize(30, 30)
        return btn

    def show_at(self, rect):
        self.move(rect.center().x() - (self.width() // 2), rect.top() - 45)
        self.show()