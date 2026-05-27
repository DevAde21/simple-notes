class Theme:
    # Cores baseadas no Notion Dark
    BG_SIDEBAR = "#191919"
    BG_MAIN = "#202020"
    BG_HOVER = "#2f2f2f"
    TEXT_PRIMARY = "#FFFFFF"
    TEXT_SECONDARY = "#9B9B9B"
    ACCENT = "#373737"
    
    STYLE = f"""
    QMainWindow {{
        background-color: {BG_MAIN};
    }}

    /* SIDEBAR */
    QFrame#Sidebar {{
        background-color: {BG_SIDEBAR};
        border-right: 1px solid {ACCENT};
    }}

    QLabel#SidebarTitle {{
        color: {TEXT_SECONDARY};
        font-weight: bold;
        font-size: 12px;
        padding: 10px;
    }}

    QListWidget {{
        background-color: transparent;
        border: none;
        outline: none;
        padding: 5px;
    }}

    QListWidget::item {{
        color: {TEXT_PRIMARY};
        padding: 8px 12px;
        border-radius: 5px;
        margin-bottom: 2px;
    }}

    QListWidget::item:selected {{
        background-color: {BG_HOVER};
        color: white;
    }}

    QListWidget::item:hover {{
        background-color: {ACCENT};
    }}

    QPushButton#NewPageBtn {{
        background-color: transparent;
        color: {TEXT_SECONDARY};
        text-align: left;
        padding: 8px 12px;
        border: none;
        border-radius: 5px;
        font-size: 14px;
    }}

    QPushButton#NewPageBtn:hover {{
        background-color: {ACCENT};
        color: white;
    }}

    /* EDITOR */
    QTextEdit {{
        background-color: {BG_MAIN};
        color: {TEXT_PRIMARY};
        border: none;
        font-family: 'Segoe UI', 'Inter', sans-serif;
        font-size: 16px;
        padding: 40px 60px;
        line-height: 1.6;
    }}

    QScrollBar:vertical {{
        border: none;
        background: {BG_MAIN};
        width: 10px;
    }}

    QScrollBar::handle:vertical {{
        background: {ACCENT};
        min-height: 20px;
        border-radius: 5px;
    }}

    /* TOOLBAR FLUTUANTE */
    QFrame#FloatingToolbar {{
        background-color: #262626;
        border: 1px solid #3f3f3f;
        border-radius: 8px;
    }}

    QPushButton#ToolbarBtn {{
        background: transparent;
        color: white;
        border: none;
        padding: 5px 10px;
        font-weight: bold;
    }}

    QPushButton#ToolbarBtn:hover {{
        background-color: #3f3f3f;
    }}
    """