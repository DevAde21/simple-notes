from PySide6.QtWidgets import QTextEdit
from PySide6.QtGui import QTextCharFormat, QFont, QTextCursor, QPalette, QColor
from PySide6.QtCore import Qt, Signal
from .floating_toolbar import FloatingToolbar

class RichEditor(QTextEdit):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAcceptRichText(True)
        self.toolbar = FloatingToolbar()
        
        # Conexões da Toolbar
        self.toolbar.btn_bold.clicked.connect(self.toggle_bold)
        self.toolbar.btn_italic.clicked.connect(self.toggle_italic)
        self.toolbar.btn_under.clicked.connect(self.toggle_underline)
        self.toolbar.btn_check.clicked.connect(self.insert_checklist)
        self.toolbar.font_size.currentTextChanged.connect(self.change_font_size)
        
        self.selectionChanged.connect(self.handle_selection)

    def handle_selection(self):
        cursor = self.textCursor()
        if cursor.hasSelection():
            # Pegar coordenadas da seleção
            rect = self.cursorRect(cursor)
            global_pos = self.viewport().mapToGlobal(rect.topLeft())
            rect.moveTo(global_pos)
            self.toolbar.show_at(rect)
        else:
            self.toolbar.hide()

    def toggle_bold(self):
        fmt = self.currentCharFormat()
        fmt.setFontWeight(QFont.Bold if fmt.fontWeight() != QFont.Bold else QFont.Normal)
        self.mergeCurrentCharFormat(fmt)

    def toggle_italic(self):
        fmt = self.currentCharFormat()
        fmt.setFontItalic(not fmt.fontItalic())
        self.mergeCurrentCharFormat(fmt)

    def toggle_underline(self):
        fmt = self.currentCharFormat()
        fmt.setFontUnderline(not fmt.fontUnderline())
        self.mergeCurrentCharFormat(fmt)

    def change_font_size(self, size):
        fmt = self.currentCharFormat()
        fmt.setFontPointSize(float(size))
        self.mergeCurrentCharFormat(fmt)

    def insert_checklist(self):
        cursor = self.textCursor()
        cursor.insertText("☐ ")
        self.setFocus()

    def mousePressEvent(self, event):
        # Lógica de clique no checklist (Unicode Toggle)
        cursor = self.cursorForPosition(event.pos())
        cursor.movePosition(QTextCursor.NextCharacter, QTextCursor.KeepAnchor)
        char = cursor.selectedText()
        
        if char == "☐":
            cursor.insertText("☑")
            return
        elif char == "☑":
            cursor.insertText("☐")
            return
            
        super().mousePressEvent(event)

    def keyPressEvent(self, event):
        # Atalhos
        if event.modifiers() == Qt.ControlModifier:
            if event.key() == Qt.Key_B: self.toggle_bold(); return
            if event.key() == Qt.Key_I: self.toggle_italic(); return
            if event.key() == Qt.Key_U: self.toggle_underline(); return
            
        super().keyPressEvent(event)