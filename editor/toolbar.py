from PySide6.QtWidgets import QFrame, QHBoxLayout, QPushButton
from PySide6.QtCore import Qt

class BottomToolbar(QFrame):
    def __init__(self, editor, parent=None):
        super().__init__(parent)
        self.setObjectName("BottomToolbar")
        self.setFixedHeight(50)
        self.editor = editor
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 0, 20, 0)
        layout.setSpacing(10)
        
        # Referências dos botões
        self.btn_bold = self.add_btn("B", "bold")
        self.btn_italic = self.add_btn("I", "italic")
        self.btn_under = self.add_btn("U", "under")
        
        layout.addStretch()
        
        # Conecta o sinal do editor para atualizar os botões
        self.editor.format_changed.connect(self.update_button_states)

    def add_btn(self, text, action):
        btn = QPushButton(text)
        btn.setObjectName("ToolbarBtn")
        btn.setFixedSize(35, 35)
        btn.setCheckable(True) # Ativa estado selecionável
        btn.setCursor(Qt.PointingHandCursor)
        btn.clicked.connect(lambda: self.editor.toggle_format(action))
        self.layout().addWidget(btn)
        return btn

    def update_button_states(self, is_bold, is_italic, is_under):
        """Sincroniza os botões com o estilo na posição do cursor"""
        # Bloqueia sinais para evitar gatilhos circulares
        self.btn_bold.blockSignals(True)
        self.btn_italic.blockSignals(True)
        self.btn_under.blockSignals(True)
        
        self.btn_bold.setChecked(is_bold)
        self.btn_italic.setChecked(is_italic)
        self.btn_under.setChecked(is_under)
        
        self.btn_bold.blockSignals(False)
        self.btn_italic.blockSignals(False)
        self.btn_under.blockSignals(False)