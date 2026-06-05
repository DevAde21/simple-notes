import ctypes
from PySide6.QtWidgets import QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QStackedWidget, QLabel, QPushButton
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QPainter, QPen, QColor
from .theme import Theme
from .sidebar import Sidebar
from .dialogs import CustomInputDialog
from editor.rich_editor import RichEditor
from editor.toolbar import BottomToolbar
from storage.database import Database
from storage.repository import NotebookRepository

class SidebarToggleButton(QPushButton):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("SidebarToggle")
        self.setFixedSize(24, 24)
        self.is_collapsed = False

    def paintEvent(self, event):
        super().paintEvent(event)
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(QPen(QColor("#9B9B9B"), 2, Qt.SolidLine, Qt.RoundCap))
        if not self.is_collapsed: # Seta esquerda
            p.drawLine(14, 8, 10, 12); p.drawLine(10, 12, 14, 16)
        else: # Seta direita
            p.drawLine(10, 8, 14, 12); p.drawLine(14, 12, 10, 16)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Simple Notes")
        self.resize(1100, 800)
        self.apply_dark_bar()
        
        self.repo = NotebookRepository(Database())
        self.current_pid = None
        self.setStyleSheet(Theme.STYLE)
        
        self.autosave_timer = QTimer()
        self.autosave_timer.setSingleShot(True)
        self.autosave_timer.timeout.connect(self.save_current)
        
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.main_layout = QHBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)
        
        self.sidebar = Sidebar(self.repo)
        self.stack = QStackedWidget()
        
        self.empty_view = QLabel("Selecione ou crie uma nota")
        self.empty_view.setAlignment(Qt.AlignCenter)
        self.empty_view.setStyleSheet("color: #444; font-size: 18px;")
        
        self.editor_panel = QWidget()
        ep_layout = QVBoxLayout(self.editor_panel)
        ep_layout.setContentsMargins(0, 0, 0, 0)
        ep_layout.setSpacing(0)
        
        self.editor = RichEditor()
        self.toolbar = BottomToolbar(self.editor)
        
        ep_layout.addWidget(self.editor)
        ep_layout.addWidget(self.toolbar)
        
        self.stack.addWidget(self.empty_view)
        self.stack.addWidget(self.editor_panel)
        
        self.main_layout.addWidget(self.sidebar)
        self.main_layout.addWidget(self.stack)
        
        self.sidebar_toggle = SidebarToggleButton(self.central_widget)
        self.sidebar_toggle.setCursor(Qt.PointingHandCursor)
        self.sidebar_toggle.clicked.connect(self.toggle_sidebar)
        
        self.sidebar.page_selected.connect(self.load_page)
        self.sidebar.btn_new.clicked.connect(self.add_page)
        self.editor.content_changed.connect(self.trigger_autosave)
        
        self.sidebar.refresh()
        self.load_last_or_empty()
        QTimer.singleShot(100, self.update_toggle_button_position)

    def update_toggle_button_position(self):
        y = 30
        if self.sidebar.isVisible():
            x = self.sidebar.width() - 12
            self.sidebar_toggle.is_collapsed = False
            self.sidebar_toggle.setStyleSheet(f"background-color: {Theme.BG_SIDEBAR};")
        else:
            x = 20
            self.sidebar_toggle.is_collapsed = True
            self.sidebar_toggle.setStyleSheet(f"background-color: {Theme.BG_MAIN};")
        self.sidebar_toggle.move(x, y)
        self.sidebar_toggle.update()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.update_toggle_button_position()

    def toggle_sidebar(self):
        self.sidebar.setVisible(not self.sidebar.isVisible())
        self.update_toggle_button_position()

    def apply_dark_bar(self):
        try:
            ctypes.windll.dwmapi.DwmSetWindowAttribute(self.winId(), 20, ctypes.byref(ctypes.c_int(1)), 4)
        except: pass

    def trigger_autosave(self):
        if self.current_pid:
            self.autosave_timer.start(1500)

    def add_page(self):
        d = CustomInputDialog("Nova Página", "Título:", self)
        if d.exec():
            pid = self.repo.create_page(d.get_text() or "Sem título")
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
            self.editor.setHtml(data[2] or "")
            self.editor.verticalScrollBar().setValue(data[3])
            c = self.editor.textCursor()
            c.setPosition(min(data[4], len(self.editor.toPlainText())))
            self.editor.setTextCursor(c)
            self.editor.document().clearUndoRedoStacks()
            self.editor.blockSignals(False)
            self.stack.setCurrentIndex(1)
            self.sidebar.set_active_page(pid)
            self.repo.set_last_page(pid)

    def save_current(self):
        if self.current_pid and self.stack.currentIndex() == 1:
            title = ""
            for i in range(self.sidebar.list.count()):
                it = self.sidebar.list.item(i)
                if it.data(Qt.UserRole) == self.current_pid: title = it.text(); break
            
            self.repo.update_page(self.current_pid, title, self.editor.toHtml(),
                                 self.editor.verticalScrollBar().value(),
                                 self.editor.textCursor().position())

    def load_last_or_empty(self):
        last = self.repo.get_last_page()
        if last and self.repo.get_page(last): self.load_page(last)
        elif self.sidebar.list.count() > 0: 
            self.load_page(self.sidebar.list.item(0).data(Qt.UserRole))
        else: self.stack.setCurrentIndex(0)

    def closeEvent(self, event):
        self.save_current()
        super().closeEvent(event)