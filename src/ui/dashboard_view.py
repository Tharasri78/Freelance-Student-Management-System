import datetime
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QFrame, QGroupBox
)
from PySide6.QtCore import Qt, Signal

from .widgets import StatCard
from ..utils.pdf_generator import format_currency

class DashboardView(QWidget):
    request_navigation = Signal(str, str)

    def __init__(self, db_manager, file_manager, parent=None):
        super().__init__(parent)
        self.db = db_manager
        self.fm = file_manager
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(18, 18, 18, 18)
        main_layout.setSpacing(14)

        # Title
        lbl_title = QLabel("Dashboard Overview")
        lbl_title.setStyleSheet("font-size: 18px; font-weight: bold; color: #1A365D;")
        main_layout.addWidget(lbl_title)

        # Top 6 Stat Cards
        grid_stats = QGridLayout()
        grid_stats.setSpacing(12)

        self.card_total_students = StatCard("TOTAL STUDENTS", "0")
        self.card_new_month = StatCard("NEW THIS MONTH", "0")
        self.card_fees_month = StatCard("FEES COLLECTED THIS MONTH", "₹ 0.00")
        self.card_fees_balance = StatCard("TOTAL BALANCE FEES", "₹ 0.00")
        self.card_certs = StatCard("CERTIFICATES ISSUED", "0")
        self.card_placed = StatCard("STUDENTS PLACED", "0")

        grid_stats.addWidget(self.card_total_students, 0, 0)
        grid_stats.addWidget(self.card_new_month, 0, 1)
        grid_stats.addWidget(self.card_fees_month, 0, 2)
        grid_stats.addWidget(self.card_fees_balance, 1, 0)
        grid_stats.addWidget(self.card_certs, 1, 1)
        grid_stats.addWidget(self.card_placed, 1, 2)

        main_layout.addLayout(grid_stats)

        # Middle Widgets: This Month's Fee Collection + This Month's Placements
        mid_layout = QHBoxLayout()
        mid_layout.setSpacing(14)

        # Fee Summary Group
        grp_m_fee = QGroupBox("THIS MONTH'S FEE COLLECTION")
        f_box = QVBoxLayout(grp_m_fee)
        self.lbl_m_fee_collection = QLabel("Total Collection: ₹ 0.00")
        self.lbl_m_fee_collection.setStyleSheet("font-size: 14px; font-weight: bold; color: #2B6CB0;")
        self.lbl_m_fee_students = QLabel("Students Paid: 0")
        self.lbl_m_fee_count = QLabel("Number of Payments: 0")

        f_box.addWidget(self.lbl_m_fee_collection)
        f_box.addWidget(self.lbl_m_fee_students)
        f_box.addWidget(self.lbl_m_fee_count)
        
        btn_go_fees = QPushButton("Open Fees & Collections")
        btn_go_fees.setProperty("class", "btnSecondary")
        btn_go_fees.clicked.connect(lambda: self.request_navigation.emit("Fees", ""))
        f_box.addWidget(btn_go_fees)

        mid_layout.addWidget(grp_m_fee, 1)

        # Placement Summary Group
        grp_m_place = QGroupBox("THIS MONTH'S PLACEMENTS")
        p_box = QVBoxLayout(grp_m_place)
        self.lbl_m_place_count = QLabel("Students Joined: 0")
        self.lbl_m_place_count.setStyleSheet("font-size: 14px; font-weight: bold; color: #319795;")
        self.lbl_m_place_companies = QLabel("Companies Joined: 0")
        self.lbl_m_place_latest = QLabel("Latest Joined: None")

        p_box.addWidget(self.lbl_m_place_count)
        p_box.addWidget(self.lbl_m_place_companies)
        p_box.addWidget(self.lbl_m_place_latest)

        btn_go_place = QPushButton("Open Placement Management")
        btn_go_place.setProperty("class", "btnSecondary")
        btn_go_place.clicked.connect(lambda: self.request_navigation.emit("Placement", ""))
        p_box.addWidget(btn_go_place)

        mid_layout.addWidget(grp_m_place, 1)

        main_layout.addLayout(mid_layout)

        # Recent Students Table
        grp_recent = QGroupBox("RECENT ADMISSIONS")
        rf_layout = QVBoxLayout(grp_recent)

        self.tbl_recent = QTableWidget(0, 8)
        self.tbl_recent.setHorizontalHeaderLabels([
            "Student ID", "Name", "Course", "Admission Date", "Fees Paid", "Balance", "Status", "Action"
        ])
        self.tbl_recent.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.tbl_recent.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.tbl_recent.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self.tbl_recent.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
        self.tbl_recent.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeToContents)
        self.tbl_recent.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeToContents)
        self.tbl_recent.horizontalHeader().setSectionResizeMode(6, QHeaderView.ResizeToContents)
        self.tbl_recent.horizontalHeader().setSectionResizeMode(7, QHeaderView.ResizeToContents)

        rf_layout.addWidget(self.tbl_recent)
        main_layout.addWidget(grp_recent, 1)

        self.refresh_dashboard()

    def refresh_dashboard(self):
        stats = self.db.get_dashboard_stats()
        
        self.card_total_students.set_value(str(stats["total_students"]))
        self.card_new_month.set_value(str(stats["new_this_month"]))
        self.card_fees_month.set_value(format_currency(stats["fees_collected_this_month"]))
        self.card_fees_balance.set_value(format_currency(stats["fees_balance"]))
        self.card_certs.set_value(str(stats["certificates_issued"]))
        self.card_placed.set_value(str(stats["students_placed"]))

        # Monthly Fee Summary Box
        now = datetime.datetime.now()
        rep_fee = self.db.get_monthly_fee_report(now.year, now.month)
        self.lbl_m_fee_collection.setText(f"Total Collection: {format_currency(rep_fee['total_collection'])}")
        self.lbl_m_fee_students.setText(f"Students Paid: {rep_fee['students_paid_count']}")
        self.lbl_m_fee_count.setText(f"Number of Payments: {rep_fee['num_payments']}")

        # Monthly Placement Summary Box
        rep_place = self.db.get_placements_filtered(now.year, now.month)
        self.lbl_m_place_count.setText(f"Students Joined: {rep_place['total_joined']}")
        self.lbl_m_place_companies.setText(f"Companies Joined: {rep_place['total_companies']}")
        latest_name = rep_place['records'][0]['student_name'] if rep_place['records'] else "None"
        self.lbl_m_place_latest.setText(f"Latest Joined: {latest_name}")

        # Recent Students List (Top 10)
        students = self.db.get_all_students()[:10]
        self.tbl_recent.setRowCount(0)
        
        for row, st in enumerate(students):
            self.tbl_recent.insertRow(row)
            self.tbl_recent.setItem(row, 0, QTableWidgetItem(st["student_id"]))
            self.tbl_recent.setItem(row, 1, QTableWidgetItem(st.get("name", "")))
            self.tbl_recent.setItem(row, 2, QTableWidgetItem(st.get("course_preferred", "")))
            self.tbl_recent.setItem(row, 3, QTableWidgetItem(st.get("app_date", st.get("created_at", "")[:10])))
            self.tbl_recent.setItem(row, 4, QTableWidgetItem(format_currency(st.get("paid_amount", 0.0))))
            self.tbl_recent.setItem(row, 5, QTableWidgetItem(format_currency(st.get("balance_amount", 0.0))))
            self.tbl_recent.setItem(row, 6, QTableWidgetItem(st.get("status", "Active")))

            btn_view = QPushButton("View")
            btn_view.setProperty("class", "btnSecondary")
            btn_view.setStyleSheet("padding: 2px 10px;")
            st_id = st["student_id"]
            btn_view.clicked.connect(lambda _, s=st_id: self.request_navigation.emit("EditStudent", s))

            self.tbl_recent.setCellWidget(row, 7, btn_view)
