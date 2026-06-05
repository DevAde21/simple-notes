import time
from enum import Enum, auto
from PySide6.QtWidgets import QTextEdit, QApplication
from PySide6.QtGui import QTextCursor, QTextCharFormat, QFont, QKeyEvent, QColor
from PySide6.QtCore import Qt, Signal, QPoint, QElapsedTimer

class FormatType(Enum):
    BOLD = auto()
    ITALIC = auto()
    UNDERLINE = auto()

class RichEditor(QTextEdit):
    content_changed = Signal()
    format_changed = Signal(bool, bool, bool)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("Editor")
        self.setAcceptRichText(True)
        self.setMouseTracking(True)
        self.setUndoRedoEnabled(True)
        
        # UI: Layout de folha premium
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOn)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.document().setDocumentMargin(60) 
        
        # Controle de cliques e seleção
        self._click_timer = QElapsedTimer()
        self._click_count = 0
        self._last_logical_index = -1
        self._is_internal_dragging = False # Trava para controle do caret no move
        
        # Conexões
        self.textChanged.connect(self.content_changed.emit)
        self.cursorPositionChanged.connect(self._sync_toolbar)
        self.selectionChanged.connect(self._handle_caret_visibility)

    def _handle_caret_visibility(self):
        """Monitora se deve ocultar o cursor baseado na seleção."""
        if self.textCursor().hasSelection():
            self.setCursorWidth(0)
        else:
            # Se não estiver arrastando e não tiver seleção, volta ao normal
            if not self._is_internal_dragging:
                self.setCursorWidth(1)

    def _sync_toolbar(self):
        fmt = self.currentCharFormat()
        self.format_changed.emit(
            fmt.fontWeight() == QFont.Bold, 
            fmt.fontItalic(), 
            fmt.fontUnderline()
        )

    def _get_precise_smart_cursor(self, viewport_pos: QPoint) -> QTextCursor:
        doc = self.document()
        layout = doc.documentLayout()
        doc_y = viewport_pos.y() + self.verticalScrollBar().value()
        
        last_block = doc.lastBlock()
        last_rect = layout.blockBoundingRect(last_block)
        if doc_y > last_rect.bottom():
            return self._cursor_at_line_edge(last_block, -1, viewport_pos.x())

        first_block = doc.begin()
        first_rect = layout.blockBoundingRect(first_block)
        if doc_y < first_rect.top():
            return self._cursor_at_line_edge(first_block, 0, viewport_pos.x())

        return self.cursorForPosition(viewport_pos)

    def _cursor_at_line_edge(self, block, line_idx, x_pos) -> QTextCursor:
        block_layout = block.layout()
        if block_layout.lineCount() == 0:
            return self.cursorForPosition(QPoint(x_pos, 0))
        idx = (block_layout.lineCount() - 1) if line_idx == -1 else 0
        line = block_layout.lineAt(idx)
        doc_y_center = self.document().documentLayout().blockBoundingRect(block).top() + \
                       line.y() + (line.height() / 2)
        view_y = int(doc_y_center - self.verticalScrollBar().value())
        return self.cursorForPosition(QPoint(x_pos, view_y))

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            # NUCLEAR OPTION: Entra em modo leitura no milissegundo do clique
            # Isso impede que o caret seja sequer criado pelo motor de renderização.
            self.setReadOnly(True)
            self._is_internal_dragging = True
            
            target_cursor = self._get_precise_smart_cursor(event.pos())
            current_index = target_cursor.position()
            self._last_logical_index = current_index

            # Triple Click Detection
            interval = QApplication.styleHints().mouseDoubleClickInterval()
            if self._click_timer.isValid() and self._click_timer.elapsed() < interval:
                self._click_count += 1
            else:
                self._click_count = 1
            self._click_timer.restart()

            if self._click_count == 3:
                block = target_cursor.block()
                new_selection = QTextCursor(block)
                new_selection.setPosition(block.position())
                if not new_selection.movePosition(QTextCursor.NextBlock, QTextCursor.KeepAnchor):
                    new_selection.movePosition(QTextCursor.End, QTextCursor.KeepAnchor)
                self.setTextCursor(new_selection)
                return

            if event.modifiers() & Qt.ShiftModifier:
                curr = self.textCursor()
                curr.setPosition(current_index, QTextCursor.KeepAnchor)
                self.setTextCursor(curr)
            else:
                self.setTextCursor(target_cursor)
            
            self.setFocus()
            return
            
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.LeftButton:
            # Mantém o cursor invisível durante o movimento projetado
            cursor = self._get_precise_smart_cursor(event.pos())
            curr = self.textCursor()
            curr.setPosition(cursor.position(), QTextCursor.KeepAnchor)
            self.setTextCursor(curr)
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        super().mouseReleaseEvent(event)
        self._is_internal_dragging = False
        
        # Se ao soltar houver seleção, mantém em ReadOnly para garantir invisibilidade
        if self.textCursor().hasSelection():
            self.setReadOnly(True)
            self.setCursorWidth(0)
        else:
            # Se foi apenas um clique para mover o cursor, volta ao modo edição
            self.setReadOnly(False)
            self.setCursorWidth(1)
        
        self.viewport().update()

    def mouseDoubleClickEvent(self, event):
        self._click_count = 2
        if event.button() == Qt.LeftButton:
            # Garante que no duplo clique o caret também não apareça
            self.setReadOnly(True)
            cursor = self._get_precise_smart_cursor(event.pos())
            cursor.select(QTextCursor.WordUnderCursor)
            self.setTextCursor(cursor)
            self.setFocus()
            return
        super().mouseDoubleClickEvent(event)

    def keyPressEvent(self, event: QKeyEvent):
        # Qualquer interação de teclado mata o modo "ReadOnly" da seleção
        if self.isReadOnly():
            self.setReadOnly(False)
            self.setCursorWidth(1)

        # Atalhos
        if event.modifiers() == Qt.ControlModifier:
            m = {Qt.Key_B: FormatType.BOLD, Qt.Key_I: FormatType.ITALIC, Qt.Key_U: FormatType.UNDERLINE}
            if event.key() in m:
                self.toggle_format(m[event.key()])
                return
            if event.key() == Qt.Key_Z: self.undo(); return
            elif event.key() == Qt.Key_Y: self.redo(); return

        # Enter inteligente
        if event.key() in (Qt.Key_Return, Qt.Key_Enter):
            curr_fmt = self.currentCharFormat()
            cursor = self.textCursor()
            cursor.beginEditBlock()
            cursor.insertBlock()
            cursor.setCharFormat(curr_fmt)
            self.setCurrentCharFormat(curr_fmt)
            cursor.endEditBlock()
            self.ensureCursorVisible()
            return

        super().keyPressEvent(event)

    def toggle_format(self, mode: FormatType):
        # Permite formatar mesmo com a proteção visual ativada
        was_readonly = self.isReadOnly()
        self.setReadOnly(False)

        cursor = self.textCursor()
        cursor.beginEditBlock()
        fmt = QTextCharFormat()
        if mode == FormatType.BOLD:
            is_active = cursor.charFormat().fontWeight() == QFont.Bold
            fmt.setFontWeight(QFont.Normal if is_active else QFont.Bold)
        elif mode == FormatType.ITALIC:
            fmt.setFontItalic(not cursor.charFormat().fontItalic())
        elif mode == FormatType.UNDERLINE:
            fmt.setFontUnderline(not cursor.charFormat().fontUnderline())
        
        cursor.mergeCharFormat(fmt)
        self.mergeCurrentCharFormat(fmt)
        cursor.endEditBlock()
        
        if was_readonly and self.textCursor().hasSelection():
            self.setReadOnly(True)
            self.setCursorWidth(0)
            
        self.setFocus()
        self._sync_toolbar()