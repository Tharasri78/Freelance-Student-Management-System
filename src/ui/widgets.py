import os
import xml.etree.ElementTree as ET
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFileDialog, QDateEdit, QFrame
)
from PySide6.QtCore import Qt, QDate, Signal, QSize, QByteArray
from PySide6.QtGui import QPixmap, QImage, QIcon, QPainter, QColor
from PySide6.QtSvg import QSvgRenderer

# Professional blue/white calendar stylesheet — applied to every QCalendarWidget popup
CALENDAR_STYLE = """
QCalendarWidget {
    background-color: #FFFFFF;
    border: 1px solid #CBD5E0;
    border-radius: 8px;
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 12px;
    color: #2D3748;
}

/* Top navigation bar (month + year + arrows) */
QCalendarWidget QWidget#qt_calendar_navigationbar {
    background-color: #2B6CB0;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    padding: 4px 6px;
    min-height: 36px;
}

/* Month/Year buttons in navigation bar */
QCalendarWidget QToolButton {
    background-color: transparent;
    color: #FFFFFF;
    font-size: 13px;
    font-weight: 700;
    border: none;
    border-radius: 4px;
    padding: 4px 8px;
    margin: 2px;
    min-width: 28px;
}

QCalendarWidget QToolButton:hover {
    background-color: rgba(255, 255, 255, 0.20);
}

QCalendarWidget QToolButton:pressed {
    background-color: rgba(255, 255, 255, 0.35);
}

/* Prev/Next month arrow buttons */
QCalendarWidget QToolButton#qt_calendar_prevmonth,
QCalendarWidget QToolButton#qt_calendar_nextmonth {
    background-color: rgba(255, 255, 255, 0.15);
    color: #FFFFFF;
    font-size: 15px;
    font-weight: 900;
    border-radius: 4px;
    padding: 4px 10px;
    qproperty-iconSize: 0px 0px;
}

QCalendarWidget QToolButton#qt_calendar_prevmonth:hover,
QCalendarWidget QToolButton#qt_calendar_nextmonth:hover {
    background-color: rgba(255, 255, 255, 0.30);
}

/* The table area containing dates */
QCalendarWidget QTableView {
    background-color: #FFFFFF;
    selection-background-color: #2B6CB0;
    selection-color: #FFFFFF;
    color: #2D3748;
    gridline-color: #EDF2F7;
    border: none;
    outline: none;
}

QCalendarWidget QTableView::item:hover {
    background-color: #EBF8FF;
    color: #1A365D;
    border-radius: 4px;
}

QCalendarWidget QTableView::item:selected {
    background-color: #2B6CB0;
    color: #FFFFFF;
    border-radius: 4px;
    font-weight: 700;
}

/* Weekday header row (Mon, Tue, ...) */
QCalendarWidget QTableView QHeaderView::section {
    background-color: #EDF2F7;
    color: #4A5568;
    font-weight: 700;
    font-size: 11px;
    padding: 4px 2px;
    border: none;
    border-bottom: 1px solid #E2E8F0;
}

/* Days from other months (grey) */
QCalendarWidget QAbstractItemView:enabled {
    color: #2D3748;
}

/* Spin box for year inside nav */
QCalendarWidget QSpinBox {
    background-color: transparent;
    color: #FFFFFF;
    border: none;
    font-size: 13px;
    font-weight: 700;
    selection-background-color: rgba(255, 255, 255, 0.30);
    selection-color: #FFFFFF;
}

QCalendarWidget QSpinBox::up-button,
QCalendarWidget QSpinBox::down-button {
    width: 16px;
    border: none;
}

/* Month dropdown menu */
QCalendarWidget QMenu {
    background-color: #FFFFFF;
    border: 1px solid #CBD5E0;
    border-radius: 4px;
    color: #2D3748;
    font-size: 12px;
}

QCalendarWidget QMenu::item:selected {
    background-color: #2B6CB0;
    color: #FFFFFF;
}
"""

SVG_PATHS = {
    "dashboard": '<path d="M3 13h8V3H3v10zm0 8h8v-6H3v6zm10 0h8v-10h-8v10zm0-18v6h8V3h-8z" fill="currentColor"/>',
    "students": '<path d="M16 11c1.66 0 2.99-1.34 2.99-3S17.66 5 16 5c-1.66 0-3 1.34-3 3s1.34 3 3 3zm-8 0c1.66 0 2.99-1.34 2.99-3S9.66 5 8 5C6.34 5 5 6.34 5 8s1.34 3 3 3zm0 2c-2.33 0-7 1.17-7 3.5V19h14v-2.5c0-2.33-4.67-3.5-7-3.5zm8 0c-.29 0-.62.02-.97.05 1.16.84 1.97 1.97 1.97 3.45V19h6v-2.5c0-2.33-4.67-3.5-7-3.5z" fill="currentColor"/>',
    "fees": '<path d="M21 18v1c0 1.1-.9 2-2 2H5c-1.11 0-2-.9-2-2V5c0-1.1.89-2 2-2h14c1.1 0 2 .9 2 2v1h-9c-1.11 0-2 .9-2 2v8c0 1.1.89 2 2 2h9zm-9-2h10V8H12v8zm4-2.5c-.83 0-1.5-.67-1.5-1.5s.67-1.5 1.5-1.5 1.5.67 1.5 1.5-.67 1.5-1.5 1.5z" fill="currentColor"/>',
    "placement": '<path d="M20 6h-4V4c0-1.11-.89-2-2-2h-4c-1.11 0-2 .89-2 2v2H4c-1.11 0-1.99.89-1.99 2L2 19c0 1.11.89 2 2 2h16c1.11 0 2-.89 2-2V8c0-1.11-.89-2-2-2zm-6 0h-4V4h4v2z" fill="currentColor"/>',
    "certificates": '<path d="M12 1L3 5v6c0 5.55 3.84 10.74 9 12 5.16-1.26 9-6.45 9-12V5l-9-4zm-2 16l-4-4 1.41-1.41L10 14.17l6.59-6.59L18 9l-8 8z" fill="currentColor"/>',
    "reports": '<path d="M19 3H5c-1.1 0-2 .9-2 2v14c0 1.1.9 2 2 2h14c1.1 0 2-.9 2-2V5c0-1.1-.9-2-2-2zM9 17H7v-7h2v7zm4 0h-2V7h2v10zm4 0h-2v-4h2v4z" fill="currentColor"/>',
    "settings": '<path d="M19.43 12.98c.04-.32.07-.64.07-.98s-.03-.66-.07-.98l2.11-1.65c.19-.15.24-.42.12-.64l-2-3.46c-.12-.22-.39-.3-.61-.22l-2.49 1c-.52-.4-1.08-.73-1.69-.98l-.38-2.65C14.46 2.18 14.25 2 14 2h-4c-.25 0-.46.18-.49.42l-.38 2.65c-.61.25-1.17.59-1.69.98l-2.49-1c-.23-.09-.49 0-.61.22l-2 3.46c-.13.22-.07.49.12.64l2.11 1.65c-.04.32-.07.65-.07.98s.03.66.07.98l-2.11 1.65c-.19.15-.24.42-.12.64l2 3.46c.12.22.39.3.61.22l2.49-1c.52.4 1.08.73 1.69.98l.38 2.65c.03.24.24.42.49.42h4c.25 0 .46-.18.49-.42l.38-2.65c.61-.25 1.17-.59 1.69-.98l2.49 1c.23.09.49 0 .61-.22l2-3.46c.12-.22.07-.49-.12-.64l-2.11-1.65zM12 15.5c-1.93 0-3.5-1.57-3.5-3.5s1.57-3.5 3.5-3.5 3.5 1.57 3.5 3.5-1.57 3.5-3.5 3.5z" fill="currentColor"/>',
    "backup": '<path d="M19.35 10.04C18.67 6.59 15.64 4 12 4 9.11 4 6.6 5.64 5.35 8.04 2.34 8.36 0 10.91 0 14c0 3.31 2.69 6 6 6h13c2.76 0 5-2.24 5-5 0-2.64-2.05-4.78-4.65-4.96zM14 13v4h-4v-4H7l5-5 5 5h-3z" fill="currentColor"/>',
    "search": '<path d="M15.5 14h-.79l-.28-.27C15.41 12.59 16 11.11 16 9.5 16 5.91 13.09 3 9.5 3S3 5.91 3 9.5 5.91 16 9.5 16c1.61 0 3.09-.59 4.23-1.57l.27.28v.79l5 4.99L20.49 19l-4.99-5zm-6 0C7.01 14 5 11.99 5 9.5S7.01 5 9.5 5 14 7.01 14 9.5 11.99 14 9.5 14z" fill="currentColor"/>',
    "add": '<path d="M19 13h-6v6h-2v-6H5v-2h6V5h2v6h6v2z" fill="currentColor"/>',
    "folder": '<path d="M10 4H4c-1.1 0-1.99.9-1.99 2L2 18c0 1.1.9 2 2 2h16c1.1 0 2-.9 2-2V8c0-1.1-.9-2-2-2h-8l-2-2z" fill="currentColor"/>',
    "open": '<path d="M19 19H5V5h7V3H5c-1.11 0-2 .9-2 2v14c0 1.1.89 2 2 2h14c1.1 0 2-.9 2-2v-7h-2v7zM14 3v2h3.59l-9.83 9.83 1.41 1.41L19 6.41V10h2V3h-7z" fill="currentColor"/>',
    "delete": '<path d="M6 19c0 1.1.9 2 2 2h8c1.1 0 2-.9 2-2V7H6v12zM19 4h-3.5l-1-1h-5l-1 1H5v2h14V4z" fill="currentColor"/>',
    "replace": '<path d="M12 6v3l4-4-4-4v3c-4.42 0-8 3.58-8 8 0 1.57.46 3.03 1.24 4.26L6.7 14.8C6.25 13.95 6 13 6 12c0-3.31 2.69-6 6-6zm6.76 1.74L17.3 9.2c.45.85.7 1.8.7 2.8 0 3.31-2.69 6-6 6v-3l-4 4 4 4v-3c4.42 0 8-3.58 8-8 0-1.57-.46-3.03-1.24-4.26z" fill="currentColor"/>',
    "print": '<path d="M19 8H5c-1.66 0-3 1.34-3 3v6h4v4h12v-4h4v-6c0-1.66-1.34-3-3-3zm-4 11H9v-5h6v5zm4-7c-.55 0-1-.45-1-1s.45-1 1-1 1 .45 1 1-.45 1-1 1zm-2-9H7v4h10V3z" fill="currentColor"/>',
    "pdf": '<path d="M20 2H8c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h12c1.1 0 2-.9 2-2V4c0-1.1-.9-2-2-2zm-8.5 7.5c0 .83-.67 1.5-1.5 1.5H9v2H7.5V7H10c.83 0 1.5.67 1.5 1.5v1zm5 2c0 .83-.67 1.5-1.5 1.5h-2.5V7H15c.83 0 1.5.67 1.5 1.5v3zm4-3H19v1h1.5V11H19v2h-1.5V7h3v1.5zM9 9.5h1v-1H9v1zm4.5 2h1v-3h-1v3zM4 6H2v14c0 1.1.9 2 2 2h14v-2H4V6z" fill="currentColor"/>'
}

def create_svg_icon(icon_name: str, color_hex: str = "#FFFFFF", size: int = 24) -> QIcon:
    """Renders a vector SVG icon into a high-res QIcon matching specified color and size."""
    svg_body = SVG_PATHS.get(icon_name, SVG_PATHS["dashboard"])
    svg_xml = f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" fill="{color_hex}">{svg_body}</svg>'
    
    byte_array = QByteArray(svg_xml.encode('utf-8'))
    renderer = QSvgRenderer(byte_array)
    
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.transparent)
    
    painter = QPainter(pixmap)
    renderer.render(painter)
    painter.end()
    
    return QIcon(pixmap)


class StatCard(QFrame):
    def __init__(self, title: str, value: str = "0", accent_color: str = "#2B6CB0", parent=None):
        super().__init__(parent)
        self.setProperty("class", "statCard")
        self.setStyleSheet(f"""
            QFrame.statCard {{
                background-color: #FFFFFF;
                border-radius: 8px;
                border: 1px solid #E2E8F0;
                border-left: 4px solid {accent_color};
            }}
            QFrame.statCard:hover {{
                border-color: #CBD5E0;
                border-left: 4px solid {accent_color};
                background-color: #F8FAFC;
            }}
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(2)
        
        self.lbl_title = QLabel(title.upper())
        self.lbl_title.setStyleSheet("color: #718096; font-size: 11px; font-weight: 700; letter-spacing: 0.5px;")
        
        self.lbl_value = QLabel(value)
        self.lbl_value.setStyleSheet("color: #1A365D; font-size: 22px; font-weight: 800; margin-top: 2px;")
        
        layout.addWidget(self.lbl_title)
        layout.addWidget(self.lbl_value)

    def set_value(self, val: str):
        self.lbl_value.setText(str(val))


class SafeDateEdit(QDateEdit):
    def __init__(self, parent=None, is_dob: bool = False):
        super().__init__(parent)
        self.setCalendarPopup(True)
        self.setDisplayFormat("yyyy-MM-dd")
        self.setDate(QDate.currentDate())
        
        if is_dob:
            self.setMaximumDate(QDate.currentDate())

        cal = self.calendarWidget()
        if cal:
            cal.setStyleSheet(CALENDAR_STYLE)
            cal.setGridVisible(False)

    def get_date_str(self) -> str:
        return self.date().toString("yyyy-MM-dd")

    def set_date_str(self, date_str: str):
        if not date_str:
            self.setDate(QDate.currentDate())
            return
        qd = QDate.fromString(date_str, "yyyy-MM-dd")
        if qd.isValid():
            self.setDate(qd)
        else:
            try:
                parts = [int(x) for x in date_str.split("-")]
                if len(parts) == 3:
                    self.setDate(QDate(parts[0], parts[1], parts[2]))
            except Exception:
                self.setDate(QDate.currentDate())


class SinglePhotoBox(QFrame):
    photo_changed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.photo_path = ""
        
        self.setFixedSize(140, 185)
        self.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border: 2px dashed #CBD5E0;
                border-radius: 8px;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(4)
        
        self.lbl_preview = QLabel("No Photo")
        self.lbl_preview.setAlignment(Qt.AlignCenter)
        self.lbl_preview.setStyleSheet("color: #A0AEC0; font-size: 11px; border: none;")
        
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(4)
        
        self.btn_upload = QPushButton("Upload")
        self.btn_upload.setProperty("class", "btnSecondary")
        self.btn_upload.setStyleSheet("padding: 3px 6px; font-size: 11px;")
        self.btn_upload.clicked.connect(self.choose_photo)
        
        self.btn_remove = QPushButton("Remove")
        self.btn_remove.setProperty("class", "btnDanger")
        self.btn_remove.setStyleSheet("padding: 3px 6px; font-size: 11px;")
        self.btn_remove.clicked.connect(self.clear_photo)
        
        btn_layout.addWidget(self.btn_upload)
        btn_layout.addWidget(self.btn_remove)
        
        layout.addWidget(self.lbl_preview, 1)
        layout.addLayout(btn_layout)

    def set_photo_path(self, path: str):
        self.photo_path = path or ""
        if self.photo_path and os.path.exists(self.photo_path):
            pixmap = QPixmap(self.photo_path)
            if not pixmap.isNull():
                scaled = pixmap.scaled(120, 125, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                self.lbl_preview.setPixmap(scaled)
                self.lbl_preview.setText("")
                return
        self.lbl_preview.setPixmap(QPixmap())
        self.lbl_preview.setText("No Photo")

    def choose_photo(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select Student Photo", "", "Image Files (*.jpg *.jpeg *.png)"
        )
        if file_path:
            self.set_photo_path(file_path)
            self.photo_changed.emit(self.photo_path)

    def clear_photo(self):
        self.set_photo_path("")
        self.photo_changed.emit("")

