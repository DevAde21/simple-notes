from PySide6.QtWidgets import QTextEdit, QSizePolicy
from PySide6.QtGui import QTextCursor, QFont, QTextCharFormat, QKeyEvent
from PySide6.QtCore import Qt, Signal, QTimer

class RichEditor(QTextEdit):
    content_changed = Signal()
    format_changed = Signal(bool, bool, bool)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("Editor")
        self.setUndoRedoEnabled(True)
        self.setMouseTracking(True)
        
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Minimum)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        
        # Margens nativas: 60px laterais, 40px no topo para compensar a falta do título
        self.document().setDocumentMargin(60) 
        
        self.textChanged.connect(self.update_geometry)
        self.textChanged.connect(self.content_changed.emit)
        self.cursorPositionChanged.connect(self.update_format_status)
        self.selectionChanged.connect(self.handle_selection_cursor)

    def handle_selection_cursor(self):
        if self.textCursor().hasSelection():
            self.setCursorWidth(0)
        else:
            self.setCursorWidth(1)

    def update_geometry(self):
        """Ajusta a altura para que a página cresça naturalmente"""
        doc_height = self.document().documentLayout().documentSize().height()
        
        # Garantimos um espaço vazio generoso no final (300px) para conforto visual
        new_height = doc_height + 300
        
        if abs(self.height() - int(new_height)) > 2:
            self.setFixedHeight(int(new_height))

    def keyPressEvent(self, event: QKeyEvent):
        if event.modifiers() == Qt.ControlModifier:
            if event.key() == Qt.Key_Z: self.undo(); return
            elif event.key() == Qt.Key_Y: self.redo(); return
            elif event.key() == Qt.Key_B: self.toggle_format("bold"); return
            elif event.key() == Qt.Key_I: self.toggle_format("italic"); return
            elif event.key() == Qt.Key_U: self.toggle_format("under"); return

        boundaries = [Qt.Key_Space, Qt.Key_Return, Qt.Key_Enter, Qt.Key_Tab,
                      Qt.Key_Period, Qt.Key_Comma, Qt.Key_Exclam, Qt.Key_Question]

        if event.key() in boundaries:
            cursor = self.textCursor()
            cursor.beginEditBlock()
            super().keyPressEvent(event)
            cursor.endEditBlock()
            return

        super().keyPressEvent(event)

    def toggle_format(self, fmt_type):
        cursor = self.textCursor()
        cursor.beginEditBlock()
        fmt = QTextCharFormat()
        if fmt_type == "bold":
            is_bold = cursor.charFormat().fontWeight() == QFont.Bold
            fmt.setFontWeight(QFont.Normal if is_bold else QFont.Bold)
        elif fmt_type == "italic":
            fmt.setFontItalic(not cursor.charFormat().fontItalic())
        elif fmt_type == "under":
            fmt.setFontUnderline(not cursor.charFormat().fontUnderline())
        
        cursor.mergeCharFormat(fmt)
        self.mergeCurrentCharFormat(fmt)
        cursor.endEditBlock()
        self.setFocus()
        self.update_format_status()

    def update_format_status(self):
        fmt = self.currentCharFormat()
        is_bold = fmt.fontWeight() == QFont.Bold
        is_italic = fmt.fontItalic()
        is_under = fmt.fontUnderline()
        self.format_changed.emit(is_bold, is_italic, is_under)

    def mousePressEvent(self, event):
        if event.button() == Qt.RightButton:
            cursor = self.textCursor()
            if cursor.hasSelection():
                click_pos = self.cursorForPosition(event.pos()).position()
                if cursor.selectionStart() <= click_pos <= cursor.selectionEnd():
                    return 
        super().mousePressEvent(event)