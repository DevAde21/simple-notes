from PySide6.QtWidgets import QFrame, QVBoxLayout, QLabel, QListWidget, QPushButton, QHBoxLayout, QMenu, QAbstractItemView
from PySide6.QtCore import Qt, Signal, QTimer
from .dialogs import CustomInputDialog

class Sidebar(QFrame):
    page_selected = Signal(int)

    def __init__(self, repo, parent=None):
        super().__init__(parent)
        self.setObjectName("Sidebar")
        self.setFixedWidth(250)
        self.repo = repo
        
        layout = QVBoxLayout(self)
        
        header = QHBoxLayout()
        title = QLabel("PÁGINAS")
        title.setObjectName("SidebarTitle")
        self.btn_close = QPushButton("◂")
        self.btn_close.setFixedSize(30, 30)
        self.btn_close.setCursor(Qt.PointingHandCursor)
        self.btn_close.setStyleSheet("border:none; color:gray; font-size:18px;")
        
        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.btn_close)
        
        self.list = QListWidget()
        self.list.setDragEnabled(True)
        self.list.setAcceptDrops(True)
        self.list.setDragDropMode(QAbstractItemView.InternalMove)
        
        self.list.model().rowsMoved.connect(lambda: QTimer.singleShot(100, self.on_reorder))
        
        self.btn_new = QPushButton("+ Nova Página")
        self.btn_new.setObjectName("NewPageBtn")
        self.btn_new.setCursor(Qt.PointingHandCursor)
        
        layout.addLayout(header)
        layout.addWidget(self.list)
        layout.addWidget(self.btn_new)
        
        self.list.setContextMenuPolicy(Qt.CustomContextMenu)
        self.list.customContextMenuRequested.connect(self.show_menu)
        self.list.currentRowChanged.connect(self.on_row_changed)

    def refresh(self):
        self.list.blockSignals(True)
        self.list.clear()
        pages = self.repo.get_all_pages()
        for pid, title in pages:
            self.list.addItem(str(title))
            item = self.list.item(self.list.count() - 1)
            item.setData(Qt.UserRole, pid)
        self.list.blockSignals(False)

    def on_row_changed(self, index):
        if index < 0: return
        item = self.list.item(index)
        if item:
            pid = item.data(Qt.UserRole)
            self.page_selected.emit(pid)

    def set_active_page(self, pid):
        self.list.blockSignals(True)
        for i in range(self.list.count()):
            item = self.list.item(i)
            font = item.font()
            if item.data(Qt.UserRole) == pid:
                font.setBold(True)
                self.list.setCurrentRow(i)
            else:
                font.setBold(False)
            item.setFont(font)
        self.list.blockSignals(False)

    def on_reorder(self):
        for i in range(self.list.count()):
            item = self.list.item(i)
            pid = item.data(Qt.UserRole)
            self.repo.update_position(pid, i)

    def show_menu(self, pos):
        item = self.list.itemAt(pos)
        if not item: return
        pid = item.data(Qt.UserRole)
        
        menu = QMenu(self)
        ren = menu.addAction("Renomear")
        rem = menu.addAction("Excluir")
        
        act = menu.exec(self.list.mapToGlobal(pos))
        if act == ren:
            d = CustomInputDialog("Renomear", "Novo título:", self)
            if d.exec():
                self.repo.update_title(pid, d.get_text())
                self.refresh()
                if hasattr(self.window(), 'current_pid'):
                    self.set_active_page(self.window().current_pid)
        elif act == rem:
            self.repo.delete_page(pid)
            self.refresh()
            self.window().load_last_or_empty()