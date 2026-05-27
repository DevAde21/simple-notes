from PySide6.QtWidgets import QFrame, QVBoxLayout, QLabel, QListWidget, QPushButton, QInputDialog, QMessageBox
from PySide6.QtCore import Qt, Signal  # Adicionado o 'Qt' aqui

class Sidebar(QFrame):
    page_selected = Signal(int)
    page_added = Signal()
    page_deleted = Signal()

    def __init__(self, repo, parent=None):
        super().__init__(parent)
        self.setObjectName("Sidebar")
        self.setFixedWidth(240)
        self.repo = repo
        
        layout = QVBoxLayout(self)
        
        title = QLabel("PÁGINAS")
        title.setObjectName("SidebarTitle")
        
        self.page_list = QListWidget()
        self.btn_new = QPushButton("+ Nova Página")
        self.btn_new.setObjectName("NewPageBtn")
        
        layout.addWidget(title)
        layout.addWidget(self.page_list)
        layout.addWidget(self.btn_new)
        
        self.btn_new.clicked.connect(self.add_page)
        self.page_list.itemClicked.connect(self.on_item_clicked)
        
        # Agora o Qt.CustomContextMenu funcionará
        self.page_list.setContextMenuPolicy(Qt.CustomContextMenu)
        
        self.refresh_pages()

    def refresh_pages(self):
        self.page_list.clear()
        pages = self.repo.get_all_pages()
        for pid, title in pages:
            # Adiciona o item e armazena o ID da página nos dados do item
            self.page_list.addItem(str(title))
            item = self.page_list.item(self.page_list.count() - 1)
            item.setData(Qt.UserRole, pid)

    def add_page(self):
        title, ok = QInputDialog.getText(self, "Nova Página", "Título da página:")
        if ok and title:
            self.repo.create_page(title)
            self.refresh_pages()
            self.page_added.emit()

    def on_item_clicked(self, item):
        pid = item.data(Qt.UserRole)
        self.page_selected.emit(pid)