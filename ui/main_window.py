import ctypes
from PySide6.QtWidgets import QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QStackedWidget, QLabel, QPushButton, QScrollArea
from PySide6.QtCore import Qt, QTimer
from .theme import Theme
from .sidebar import Sidebar
from .dialogs import CustomInputDialog
from editor.rich_editor import RichEditor
from editor.toolbar import BottomToolbar
from storage.database import Database
from storage.repository import NotebookRepository

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Simple Notes")
        self.resize(1200, 800)
        self.apply_dark_bar()
        
        self.repo = NotebookRepository(Database())
        self.current_pid = None
        self.setStyleSheet(Theme.STYLE)
        
        self.autosave_timer = QTimer()
        self.autosave_timer.setSingleShot(True)
        self.autosave_timer.timeout.connect(self.save_current)
        
        main_widget = QWidget()
        self.main_layout = QHBoxLayout(main_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)
        
        self.sidebar = Sidebar(self.repo)
        self.stack = QStackedWidget()
        
        # 1. VIEW VAZIA
        self.empty_view = QWidget()
        empty_layout = QVBoxLayout(self.empty_view)
        label = QLabel("Selecione ou crie uma nota")
        label.setObjectName("EmptyStateLabel")
        label.setAlignment(Qt.AlignCenter)
        empty_layout.addWidget(label)
        
        # 2. PAINEL DO EDITOR
        self.page_panel = QWidget()
        pp_layout = QVBoxLayout(self.page_panel)
        pp_layout.setContentsMargins(0, 0, 0, 0)
        pp_layout.setSpacing(0)
        
        self.btn_open = QPushButton("▸")
        self.btn_open.setFixedSize(45, 45)
        self.btn_open.hide()

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QScrollArea.NoFrame)
        self.scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOn)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.scroll_area.setStyleSheet(f"background-color: {Theme.PAGE_COLOR}; border: none;")
        
        self.page_content = QWidget()
        self.page_content.setStyleSheet(f"background-color: {Theme.PAGE_COLOR};")
        self.page_layout = QVBoxLayout(self.page_content)
        self.page_layout.setContentsMargins(0, 0, 0, 0)
        self.page_layout.setSpacing(0)
        self.page_layout.setAlignment(Qt.AlignTop)
        
        self.editor = RichEditor()
        self.page_layout.addWidget(self.editor)
        
        self.scroll_area.setWidget(self.page_content)
        
        self.toolbar = BottomToolbar(self.editor)
        
        pp_layout.addWidget(self.btn_open)
        pp_layout.addWidget(self.scroll_area)
        pp_layout.addWidget(self.toolbar)
        
        self.stack.addWidget(self.empty_view)
        self.stack.addWidget(self.page_panel)
        
        self.main_layout.addWidget(self.sidebar)
        self.main_layout.addWidget(self.stack)
        self.setCentralWidget(main_widget)
        
        # Conexões
        self.editor.content_changed.connect(self.trigger_autosave)
        self.sidebar.page_selected.connect(self.load_page)
        self.sidebar.btn_close.clicked.connect(self.toggle_sidebar)
        self.btn_open.clicked.connect(self.toggle_sidebar)
        self.sidebar.btn_new.clicked.connect(self.add_page)
        
        self.sidebar.refresh()
        self.load_last_or_empty()

    def apply_dark_bar(self):
        try:
            ctypes.windll.dwmapi.DwmSetWindowAttribute(self.winId(), 20, ctypes.byref(ctypes.c_int(1)), 4)
        except: pass

    def trigger_autosave(self):
        if self.current_pid:
            self.autosave_timer.start(1500)

    def toggle_sidebar(self):
        v = self.sidebar.isVisible()
        self.sidebar.setVisible(not v)
        self.btn_open.setVisible(v)

    def add_page(self):
        d = CustomInputDialog("Nova Página", "Título:", self)
        if d.exec():
            txt = d.get_text().strip()
            title = txt if txt else "Sem título"
            pid = self.repo.create_page(title)
            self.sidebar.refresh()
            self.load_page(pid)

    def load_page(self, pid):
        if pid == self.current_pid: return
        self.autosave_timer.stop()
        if self.current_pid: self.save_current()
        
        data = self.repo.get_page(pid)
        if data:
            self.current_pid = pid
            self.editor.blockSignals(True)
            self.editor.setHtml(data[2] if data[2] else "")
            
            # Recalcula geometria
            self.editor.update_geometry()
            
            # Restaura scroll
            QTimer.singleShot(50, lambda: self.scroll_area.verticalScrollBar().setValue(data[3]))
            
            self.editor.document().clearUndoRedoStacks()
            self.editor.blockSignals(False)
            
            self.stack.setCurrentIndex(1)
            self.sidebar.set_active_page(pid)
            self.repo.set_last_page(pid)

    def save_current(self):
        if self.current_pid and self.stack.currentIndex() == 1:
            # Como não temos mais o título no editor, pegamos o título atual da sidebar
            # para não sobrescrever o nome da nota com vazio no banco
            current_title = ""
            for i in range(self.sidebar.list.count()):
                item = self.sidebar.list.item(i)
                if item.data(Qt.UserRole) == self.current_pid:
                    current_title = item.text()
                    break

            content = self.editor.toHtml()
            scroll = self.scroll_area.verticalScrollBar().value()
            cursor = self.editor.textCursor().position()
            self.repo.update_page(self.current_pid, current_title, content, scroll, cursor)

    def load_last_or_empty(self):
        if self.sidebar.list.count() == 0:
            self.stack.setCurrentIndex(0)
            self.current_pid = None
        else:
            last_pid = self.repo.get_last_page()
            if last_pid: self.load_page(last_pid)
            else:
                it = self.sidebar.list.item(0)
                if it: self.load_page(it.data(Qt.UserRole))

    def closeEvent(self, event):
        self.save_current()
        super().closeEvent(event)