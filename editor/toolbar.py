from PySide6.QtWidgets import QFrame, QHBoxLayout, QPushButton
from PySide6.QtCore import Qt
from .rich_editor import FormatType

class BottomToolbar(QFrame):
    def __init__(self, editor, parent=None):
        super().__init__(parent)
        self.setObjectName("BottomToolbar")
        self.setFixedHeight(50)
        self.editor = editor
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 0, 20, 0)
        layout.setSpacing(10)
        
        self.btn_bold = self.add_btn("B", FormatType.BOLD)
        self.btn_italic = self.add_btn("I", FormatType.ITALIC)
        self.btn_under = self.add_btn("U", FormatType.UNDERLINE)
        
        layout.addStretch()
        self.editor.format_changed.connect(self.update_button_states)

    def add_btn(self, text, format_type):
        btn = QPushButton(text)
        btn.setObjectName("ToolbarBtn")
        btn.setFixedSize(35, 35)
        btn.setCheckable(True)
        btn.setCursor(Qt.PointingHandCursor)
        btn.clicked.connect(lambda: self.editor.toggle_format(format_type))
        self.layout().addWidget(btn)
        return btn

    def update_button_states(self, is_bold, is_italic, is_under):
        for btn, state in [(self.btn_bold, is_bold), 
                          (self.btn_italic, is_italic), 
                          (self.btn_under, is_under)]:
            btn.blockSignals(True)
            btn.setChecked(state)
            btn.blockSignals(False)