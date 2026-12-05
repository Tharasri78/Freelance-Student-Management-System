import os
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QStackedWidget,
    QPushButton, QLabel, QFrame, QButtonGroup, QScrollArea, QSizePolicy
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap, QFont

from .styles import MAIN_STYLESHEET
from .dashboard_view import DashboardView
from .student_view import StudentListView
from .student_form import StudentFormWidget
from .fees_view import FeesView
from .placement_view import PlacementView
from .certificates_view import CertificatesView
from .reports_view import ReportsView
from .backup_view import BackupView
from .settings_view import SettingsView

from ..utils.file_manager import (
    INSTITUTE_NAME, INSTITUTE_ADDRESS, INSTITUTE_PHONE,
    INSTITUTE_EMAIL, INSTITUTE_WEBSITE, INSTITUTE_TAGLINE
)


def _make_info_item(icon_text: str, label: str, value: str, multiline: bool = False) -> QWidget:
    """Creates a single info item: text badge + label + value."""
    container = QWidget()
    h = QHBoxLayout(container)
    h.setContentsMargins(6, 4, 6, 4)
    h.setSpacing(8)
    h.setAlignment(Qt.AlignVCenter)

    # Text badge icon (NO emojis)
    icon_badge = QLabel(icon_text)
    icon_badge.setFixedSize(38, 24)
    icon_badge.setAlignment(Qt.AlignCenter)
    icon_badge.setStyleSheet("""
        background-color: #2B6CB0;
        color: #FFFFFF;
        border-radius: 5px;
        font-size: 9px;
        font-weight: 800;
        letter-spacing: 0.5px;
    """)

    # Text area
    text_container = QWidget()
    text_v = QVBoxLayout(text_container)
    text_v.setContentsMargins(0, 0, 0, 0)
    text_v.setSpacing(1)

    lbl_label = QLabel(label)
    lbl_label.setStyleSheet("color: #4A5568; font-size: 9px; font-weight: 700; letter-spacing: 0.5px; text-transform: uppercase;")

    lbl_value = QLabel(value)
    lbl_value.setWordWrap(multiline)
    lbl_value.setStyleSheet("color: #1A365D; font-size: 11px; font-weight: 600;")

    text_v.addWidget(lbl_label)
    text_v.addWidget(lbl_value)

    h.addWidget(icon_badge)
    h.addWidget(text_container)

    return container


def _make_vertical_divider() -> QFrame:
    line = QFrame()
    line.setFrameShape(QFrame.VLine)
    line.setFrameShadow(QFrame.Sunken)
    line.setStyleSheet("color: #E2E8F0; background-color: #E2E8F0;")
    line.setFixedWidth(1)
    return line


class MainWindow(QMainWindow):
    def __init__(self, db_manager, file_manager):
        super().__init__()
        self.db = db_manager
        self.fm = file_manager

        self.setWindowTitle("NEW PREMIER CNC TRAINING CENTRE - Student Management System")
        self.resize(1340, 820)
        self.setStyleSheet(MAIN_STYLESHEET)

        self.init_ui()

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # ── 1. Left Sidebar ──────────────────────────────────────────────────
        sidebar_frame = QFrame()
        sidebar_frame.setObjectName("sidebarFrame")
        sidebar_layout = QVBoxLayout(sidebar_frame)
        sidebar_layout.setContentsMargins(0, 0, 0, 0)
        sidebar_layout.setSpacing(0)

        # Sidebar Header — large full-square logo
        header_frame = QFrame()
        header_frame.setObjectName("sidebarHeader")
        h_layout = QVBoxLayout(header_frame)
        h_layout.setContentsMargins(10, 12, 10, 12)
        h_layout.setAlignment(Qt.AlignCenter)

        self.lbl_logo = QLabel()
        self.lbl_logo.setAlignment(Qt.AlignCenter)
        self.lbl_logo.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)

        logo_loaded = False
        if os.path.exists(self.fm.logo_path):
            pixmap = QPixmap(self.fm.logo_path)
            if not pixmap.isNull():
                # Scale to fill most of sidebar width, keep aspect ratio
                scaled_logo = pixmap.scaled(236, 236, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                self.lbl_logo.setPixmap(scaled_logo)
                logo_loaded = True

        if not logo_loaded:
            self.lbl_logo.setText("NEW PREMIER\nCNC")
            self.lbl_logo.setStyleSheet("color: #FFFFFF; font-weight: bold; font-size: 16px;")

        h_layout.addWidget(self.lbl_logo)
        sidebar_layout.addWidget(header_frame)

        # Navigation Buttons
        nav_buttons_container = QWidget()
        nav_layout = QVBoxLayout(nav_buttons_container)
        nav_layout.setContentsMargins(0, 6, 0, 6)
        nav_layout.setSpacing(2)

        self.btn_group = QButtonGroup(self)
        self.btn_group.setExclusive(True)

        from .widgets import create_svg_icon
        from PySide6.QtCore import QSize

        self.nav_items = [
            ("Dashboard", "dashboard", self.show_dashboard),
            ("Students", "students", self.show_student_list),
            ("Fees & Collections", "fees", self.show_fees),
            ("Placement", "placement", self.show_placement),
            ("Certificates", "certificates", self.show_certificates),
            ("Reports & Analytics", "reports", self.show_reports),
            ("Settings", "settings", self.show_settings),
            ("Backup & Restore", "backup", self.show_backup)
        ]

        self.nav_buttons = {}
        for idx, (title, icon_key, slot) in enumerate(self.nav_items):
            btn = QPushButton(f"  {title}")
            btn.setIcon(create_svg_icon(icon_key, "#CBD5E0", 18))
            btn.setIconSize(QSize(18, 18))
            btn.setProperty("class", "navBtn")
            btn.setCheckable(True)
            btn.clicked.connect(slot)
            self.btn_group.addButton(btn, idx)
            nav_layout.addWidget(btn)
            self.nav_buttons[title] = btn

        sidebar_layout.addWidget(nav_buttons_container)
        sidebar_layout.addStretch()

        main_layout.addWidget(sidebar_frame)

        # ── 2. Right Main Panel ───────────────────────────────────────────────
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)

        # ── Simple, Professional Text-Based Header Banner ─────────────────────
        top_header = QFrame()
        top_header.setObjectName("topHeaderFrame")
        top_header.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        th_layout = QVBoxLayout(top_header)
        th_layout.setContentsMargins(24, 12, 24, 12)
        th_layout.setSpacing(4)

        # Institute Name (BOLD, DARK BLUE)
        lbl_inst_title = QLabel(INSTITUTE_NAME)
        lbl_inst_title.setStyleSheet(
            "color: #1A365D; font-size: 21px; font-weight: 800; letter-spacing: 0.5px;"
        )

        # Institute Address & Contact Info (Clean Text)
        lbl_inst_info = QLabel(
            "19-A, Rathina Sabapathy Street, Saibaba Colony, Coimbatore - 641 038\n"
            "Phone: 99424 33200 / 98432 33403  |  Email: newpremiertc@gmail.com  |  Website: www.newpremiercnc.com  |  Training since 2005"
        )
        lbl_inst_info.setWordWrap(True)
        lbl_inst_info.setStyleSheet("color: #4A5568; font-size: 12px; font-weight: 600; line-height: 1.4;")

        th_layout.addWidget(lbl_inst_title)
        th_layout.addWidget(lbl_inst_info)
        right_layout.addWidget(top_header)

        # ── Stacked Views ─────────────────────────────────────────────────────
        self.stacked_widget = QStackedWidget()
        self.stacked_widget.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Expanding)

        self.view_dashboard = DashboardView(self.db, self.fm)
        self.view_dashboard.request_navigation.connect(self.handle_dashboard_navigation)

        self.view_student_list = StudentListView(self.db, self.fm)
        self.view_student_list.request_edit_student.connect(self.edit_student_profile)
        self.view_student_list.request_new_student.connect(self.show_register_form)
        self.view_student_list.student_deleted.connect(self.refresh_all_views_realtime)

        self.view_student_form = StudentFormWidget(self.db, self.fm)
        self.view_student_form.saved_successfully.connect(self.refresh_all_views_realtime)

        self.view_fees = FeesView(self.db, self.fm)
        self.view_placement = PlacementView(self.db, self.fm)
        self.view_certificates = CertificatesView(self.db, self.fm)
        self.view_reports = ReportsView(self.db, self.fm)
        self.view_backup = BackupView(self.db, self.fm)
        self.view_settings = SettingsView(self.db, self.fm)

        self.stacked_widget.addWidget(self.view_dashboard)
        self.stacked_widget.addWidget(self.view_student_list)
        self.stacked_widget.addWidget(self.view_student_form)
        self.stacked_widget.addWidget(self.view_fees)
        self.stacked_widget.addWidget(self.view_placement)
        self.stacked_widget.addWidget(self.view_certificates)
        self.stacked_widget.addWidget(self.view_reports)
        self.stacked_widget.addWidget(self.view_backup)
        self.stacked_widget.addWidget(self.view_settings)

        right_layout.addWidget(self.stacked_widget, 1)
        main_layout.addWidget(right_panel, 1)

        self.show_dashboard()

    def set_nav_active(self, title: str):
        if title in self.nav_buttons:
            self.nav_buttons[title].setChecked(True)

    def show_dashboard(self):
        self.view_dashboard.refresh_dashboard()
        self.stacked_widget.setCurrentWidget(self.view_dashboard)
        self.set_nav_active("Dashboard")

    def show_student_list(self):
        self.view_student_list.txt_search.clear()
        self.view_student_list.load_students()
        self.stacked_widget.setCurrentWidget(self.view_student_list)
        self.set_nav_active("Students")

    def show_register_form(self):
        self.view_student_form.clear_form()
        self.stacked_widget.setCurrentWidget(self.view_student_form)
        self.set_nav_active("Students")

    def edit_student_profile(self, student_id: str):
        self.view_student_form.load_student_data(student_id)
        self.stacked_widget.setCurrentWidget(self.view_student_form)
        self.set_nav_active("Students")

    def show_fees(self):
        self.view_fees.load_monthly_report()
        self.stacked_widget.setCurrentWidget(self.view_fees)
        self.set_nav_active("Fees & Collections")

    def show_placement(self):
        self.view_placement.load_data()
        self.stacked_widget.setCurrentWidget(self.view_placement)
        self.set_nav_active("Placement")

    def show_certificates(self):
        self.view_certificates.load_certificates()
        self.stacked_widget.setCurrentWidget(self.view_certificates)
        self.set_nav_active("Certificates")

    def show_reports(self):
        self.view_reports.load_reports()
        self.stacked_widget.setCurrentWidget(self.view_reports)
        self.set_nav_active("Reports & Analytics")

    def show_settings(self):
        self.stacked_widget.setCurrentWidget(self.view_settings)
        self.set_nav_active("Settings")

    def show_backup(self):
        self.view_backup.load_backup_list()
        self.stacked_widget.setCurrentWidget(self.view_backup)
        self.set_nav_active("Backup & Restore")

    def handle_dashboard_navigation(self, view_name: str, student_id: str = ""):
        if view_name == "Register":
            self.show_register_form()
        elif view_name == "EditStudent":
            self.edit_student_profile(student_id)
        elif view_name == "Fees":
            self.show_fees()
        elif view_name == "Placement":
            self.show_placement()
        elif view_name == "Students":
            self.show_student_list()
        elif view_name == "Reports":
            self.show_reports()

    def refresh_all_views_realtime(self, student_id: str = ""):
        """Refreshes all views automatically in real-time upon student save or deletion."""
        self.view_dashboard.refresh_dashboard()
        self.view_student_list.txt_search.clear()
        self.view_student_list.load_students()
        self.view_fees.load_monthly_report()
        self.view_placement.load_data()
        self.view_reports.load_reports()
        self.show_student_list()
