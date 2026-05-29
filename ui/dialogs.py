from PySide6.QtWidgets import QDialog, QVBoxLayout, QLineEdit, QLabel, QHBoxLayout, QPushButton
from .theme import Theme

class CustomInputDialog(QDialog):
    def __init__(self, title, label_text, parent=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setFixedWidth(320)
        self.setStyleSheet(Theme.STYLE)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        
        self.label = QLabel(label_text)
        self.input = QLineEdit()
        self.input.setObjectName("CustomInput")
        
        btns = QHBoxLayout()
        self.btn_cancel = QPushButton("Cancelar")
        self.btn_ok = QPushButton("Confirmar")
        self.btn_ok.setStyleSheet(f"background: {Theme.HIGHLIGHT}; padding: 5px 15px; border-radius: 4px;")
        
        btns.addWidget(self.btn_cancel)
        btns.addWidget(self.btn_ok)
        
        layout.addWidget(self.label)
        layout.addWidget(self.input)
        layout.addSpacing(10)
        layout.addLayout(btns)
        
        self.btn_ok.clicked.connect(self.accept)
        self.btn_cancel.clicked.connect(self.reject)

    def get_text(self):
        return self.input.text()