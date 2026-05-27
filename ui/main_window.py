from PySide6.QtWidgets import QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QLineEdit
from PySide6.QtCore import Qt
from .sidebar import Sidebar
from .theme import Theme
from editor.rich_editor import RichEditor
from storage.notebook_repository import NotebookRepository

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Simple Notes")
        self.resize(1100, 700)
        self.setStyleSheet(Theme.STYLE)
        
        self.repo = NotebookRepository()
        self.current_page_id = None
        
        # Central Widget
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        layout = QHBoxLayout(main_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # UI Components
        self.sidebar = Sidebar(self.repo)
        
        editor_container = QWidget()
        editor_layout = QVBoxLayout(editor_container)
        
        self.title_edit = QLineEdit()
        self.title_edit.setPlaceholderText("Título da página")
        self.title_edit.setStyleSheet("font-size: 32px; font-weight: bold; border: none; padding: 20px 60px; color: white; background: #202020;")
        
        self.editor = RichEditor()
        
        editor_layout.addWidget(self.title_edit)
        editor_layout.addWidget(self.editor)
        
        layout.addWidget(self.sidebar)
        layout.addWidget(editor_container)
        
        # Connections
        self.sidebar.page_selected.connect(self.load_page)
        
        # Load state
        self.restore_state()

    def load_page(self, page_id):
        # Se houver página aberta, não salvamos aqui (o requisito pede CTRL+S)
        self.current_page_id = page_id
        page = self.repo.get_page(page_id)
        if page:
            _, title, content, scroll, cursor = page
            self.title_edit.setText(title)
            self.editor.setHtml(content if content else "")
            self.editor.verticalScrollBar().setValue(scroll)
            
            cursor_obj = self.editor.textCursor()
            cursor_obj.setPosition(cursor)
            self.editor.setTextCursor(cursor_obj)
            
            self.repo.set_last_page(page_id)

    def save_current_page(self):
        if self.current_page_id:
            title = self.title_edit.text()
            content = self.editor.toHtml()
            scroll = self.editor.verticalScrollBar().value()
            cursor = self.editor.textCursor().position()
            self.repo.update_page(self.current_page_id, title, content, scroll, cursor)
            self.sidebar.refresh_pages()
            self.statusBar().showMessage("Salvo!", 2000)

    def keyPressEvent(self, event):
        if event.modifiers() == Qt.ControlModifier and event.key() == Qt.Key_S:
            self.save_current_page()
        super().keyPressEvent(event)

    def restore_state(self):
        last_id = self.repo.get_last_page()
        if last_id:
            self.load_page(last_id)
        else:
            pages = self.repo.get_all_pages()
            if pages:
                self.load_page(pages[0][0])