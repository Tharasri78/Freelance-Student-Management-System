# Commercial Navy & Blue Design System for NEW PREMIER CNC TRAINING CENTRE
# Primary Navy: #1A365D | Secondary Blue: #2B6CB0 | Accent: #3182CE | Surface: #FFFFFF | Background: #F8FAFC

MAIN_STYLESHEET = """
QMainWindow {
    background-color: #F8FAFC;
}

QWidget {
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 13px;
    color: #2D3748;
}

/* Sidebar Navigation */
#sidebarFrame {
    background-color: #1A365D;
    min-width: 250px;
    max-width: 250px;
    border: none;
}

#sidebarHeader {
    background-color: #0F2942;
    padding: 16px 12px;
    border-bottom: 1px solid #2C4A6F;
}

QPushButton.navBtn {
    background-color: transparent;
    color: #CBD5E0;
    text-align: left;
    padding: 12px 20px;
    font-size: 13.5px;
    font-weight: 600;
    border: none;
    border-left: 4px solid transparent;
    border-radius: 0px;
}

QPushButton.navBtn:hover {
    background-color: #2A4365;
    color: #FFFFFF;
}

QPushButton.navBtn:checked, QPushButton.navBtn.active {
    background-color: #2B6CB0;
    color: #FFFFFF;
    border-left: 4px solid #63B3ED;
    font-weight: 700;
}

/* Main Top Header */
#topHeaderFrame {
    background-color: #FFFFFF;
    border-bottom: 1px solid #E2E8F0;
    padding: 14px 24px;
}

/* Card & Content Areas */
.cardFrame {
    background-color: #FFFFFF;
    border-radius: 8px;
    border: 1px solid #E2E8F0;
    padding: 16px;
}

/* Buttons */
QPushButton.btnPrimary {
    background-color: #2B6CB0;
    color: #FFFFFF;
    font-weight: 700;
    padding: 8px 18px;
    border-radius: 6px;
    border: none;
    min-height: 28px;
}

QPushButton.btnPrimary:hover {
    background-color: #2C5282;
}

QPushButton.btnPrimary:pressed {
    background-color: #1A365D;
}

QPushButton.btnSecondary {
    background-color: #EDF2F7;
    color: #2D3748;
    font-weight: 600;
    padding: 8px 16px;
    border-radius: 6px;
    border: 1px solid #CBD5E0;
    min-height: 28px;
}

QPushButton.btnSecondary:hover {
    background-color: #E2E8F0;
    color: #1A202C;
    border-color: #A0AEC0;
}

QPushButton.btnDanger {
    background-color: #E53E3E;
    color: #FFFFFF;
    font-weight: 700;
    padding: 8px 16px;
    border-radius: 6px;
    border: none;
    min-height: 28px;
}

QPushButton.btnDanger:hover {
    background-color: #C53030;
}

QPushButton.btnSuccess {
    background-color: #38A169;
    color: #FFFFFF;
    font-weight: 700;
    padding: 8px 16px;
    border-radius: 6px;
    border: none;
    min-height: 28px;
}

QPushButton.btnSuccess:hover {
    background-color: #2F855A;
}

/* Inputs & Form Controls */
QLineEdit, QComboBox, QDateEdit, QTextEdit {
    background-color: #FFFFFF;
    border: 1px solid #CBD5E0;
    border-radius: 6px;
    padding: 6px 12px;
    color: #1A202C;
    min-height: 28px;
}

QLineEdit:focus, QComboBox:focus, QDateEdit:focus, QTextEdit:focus {
    border: 2px solid #3182CE;
    background-color: #FFFFFF;
}

QComboBox::drop-down {
    border: none;
    width: 24px;
}

QComboBox QAbstractItemView {
    background-color: #FFFFFF;
    border: 1px solid #CBD5E0;
    selection-background-color: #2B6CB0;
    selection-color: #FFFFFF;
    padding: 4px;
}

QGroupBox {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 8px;
    margin-top: 8px;
    padding: 18px 14px 14px 14px;
    color: #1A365D;
    font-weight: 700;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
    background-color: #FFFFFF;
}

QLabel {
    line-height: 1.25;
}

/* Tables */
QTableWidget {
    background-color: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 6px;
    gridline-color: #EDF2F7;
    selection-background-color: #EBF8FF;
    selection-color: #2B6CB0;
    outline: none;
    alternate-background-color: #FBFDFF;
    font-size: 13px;
    show-decoration-selected: 1;
}

QTableWidget::item {
    padding: 6px 8px;
    border-bottom: 1px solid #F0F4F8;
    border-right: 1px solid #F7FAFC;
}

QTableWidget::item:hover {
    background-color: #F7FBFF;
}

QTableCornerButton::section {
    background-color: #F7FAFC;
    border: none;
    border-bottom: 2px solid #E2E8F0;
}

QHeaderView {
    background-color: #F7FAFC;
}

QHeaderView::section:vertical {
    background-color: #F7FAFC;
    color: #718096;
    font-size: 12px;
    font-weight: 600;
    padding: 4px 6px;
    border: none;
    border-right: 1px solid #EDF2F7;
    border-bottom: 1px solid #E2E8F0;
}

QHeaderView::section {
    background-color: #F7FAFC;
    color: #1A365D;
    font-weight: 700;
    font-size: 13px;
    padding: 10px 12px;
    border: none;
    border-bottom: 2px solid #E2E8F0;
    text-transform: uppercase;
    letter-spacing: 0px;
}

/* Tabs */
QTabWidget::pane {
    border: 1px solid #E2E8F0;
    background-color: #FFFFFF;
    border-bottom-left-radius: 6px;
    border-bottom-right-radius: 6px;
}

QTabBar::tab {
    background-color: #EDF2F7;
    color: #4A5568;
    font-weight: 600;
    padding: 9px 14px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    margin-right: 3px;
    min-height: 20px;
}

QTabBar::tab:hover {
    background-color: #E2E8F0;
    color: #1A365D;
}

QTabBar::tab:selected {
    background-color: #FFFFFF;
    color: #2B6CB0;
    font-weight: 700;
    border-top: 3px solid #2B6CB0;
}

/* Scrollbars */
QScrollBar:vertical {
    border: none;
    background: #F7FAFC;
    width: 8px;
}

QScrollBar::handle:vertical {
    background: #CBD5E0;
    border-radius: 4px;
    min-height: 24px;
}

QScrollBar::handle:vertical:hover {
    background: #A0AEC0;
}

QScrollBar:horizontal {
    border: none;
    background: #F7FAFC;
    height: 8px;
}

QScrollBar::handle:horizontal {
    background: #CBD5E0;
    border-radius: 4px;
    min-width: 24px;
}

QScrollBar::handle:horizontal:hover {
    background: #A0AEC0;
}
"""
