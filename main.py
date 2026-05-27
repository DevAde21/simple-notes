import sys
import os
from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QIcon, QFontDatabase
from ui.main_window import MainWindow

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Simple Notes")
    
    # Carregar ícone se existir
    icon_path = os.path.join(os.path.dirname(__file__), "assets", "app.ico")
    if os.path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))

    window = MainWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()