class Theme:
    BG_SIDEBAR = "#191919"
    BG_MAIN = "#202020" 
    PAGE_COLOR = "#202020" 
    BG_HOVER = "#2f2f2f"
    ACCENT = "#373737"
    TEXT_PRIMARY = "#FFFFFF"
    TEXT_SECONDARY = "#9B9B9B"
    HIGHLIGHT = "#005a9e"
    UI_ACTIVE = "#00aaff"
    SCROLL_HANDLE = "#4f4f4f"

    STYLE = f"""
    * {{ outline: none; }}
    QMainWindow, QDialog {{ background-color: {BG_MAIN}; color: {TEXT_PRIMARY}; font-family: 'Inter', 'Segoe UI', sans-serif; }}
    
    QFrame#Sidebar {{ background-color: {BG_SIDEBAR}; border-right: 1px solid {ACCENT}; }}
    QLabel#SidebarTitle {{ color: {TEXT_SECONDARY}; font-weight: bold; padding: 24px 15px 10px 20px; font-size: 11px; text-transform: uppercase; letter-spacing: 1.5px; }}
    
    QListWidget {{ background: transparent; border: none; }}
    QListWidget::item {{ color: {TEXT_PRIMARY}; padding: 12px; border-radius: 6px; margin: 2px 8px; }}
    QListWidget::item:selected {{ background-color: {BG_HOVER}; border: none; color: white; }}
    QListWidget::item:hover {{ background-color: {ACCENT}; }}

    QPushButton#NewPageBtn {{ background: transparent; color: {TEXT_SECONDARY}; text-align: left; padding: 15px 20px; border: none; font-size: 14px; font-weight: 500; }}
    QPushButton#NewPageBtn:hover {{ background: {BG_HOVER}; color: white; }}

    QPushButton#SidebarToggle {{
        background-color: {BG_SIDEBAR};
        border: 1px solid {ACCENT};
        border-radius: 12px;
    }}

    QTextEdit#Editor {{ 
        background-color: {PAGE_COLOR}; 
        color: {TEXT_PRIMARY}; 
        border: none; 
        font-size: 18px; 
        line-height: 160%;
        selection-background-color: {HIGHLIGHT};
    }}

    QFrame#BottomToolbar {{ background: {BG_SIDEBAR}; border-top: 1px solid {ACCENT}; }}
    
    QPushButton#ToolbarBtn {{ 
        background: transparent; color: white; border: none; 
        border-radius: 4px; font-weight: bold; min-width: 38px; height: 38px; 
    }}
    QPushButton#ToolbarBtn:hover {{ background: {ACCENT}; }}
    QPushButton#ToolbarBtn:checked {{ background-color: {BG_HOVER}; color: {UI_ACTIVE}; }}

    /* SCROLLBAR MODERNA E ESTÁTICA (Reserva de espaço) */
    QScrollBar:vertical {{
        border: none;
        background: {BG_MAIN}; /* Mesma cor do editor para não parecer uma 'barra' separada */
        width: 14px;
        margin: 0px;
    }}

    QScrollBar::handle:vertical {{
        background: {SCROLL_HANDLE};
        min-height: 30px;
        border-radius: 7px;
        margin: 4px; /* Cria o efeito de pílula centralizada */
    }}

    QScrollBar::handle:vertical:hover {{
        background: {TEXT_SECONDARY};
    }}

    /* Remove os botões de seta e áreas de clique chatas */
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0px;
    }}
    QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
        background: none;
    }}

    QLineEdit#CustomInput {{ background: {BG_HOVER}; border: 1px solid {ACCENT}; border-radius: 6px; padding: 10px; color: white; }}
    """