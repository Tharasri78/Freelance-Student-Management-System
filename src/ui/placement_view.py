import datetime
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QComboBox,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QGroupBox, QFrame
)
from PySide6.QtCore import Qt

from .widgets import StatCard
from ..utils.pdf_generator import format_currency

MONTH_NAMES = [
    "All Months", "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December"
]

class PlacementView(QWidget):
    def __init__(self, db_manager, file_manager, parent=None):
        super().__init__(parent)
        self.db = db_manager
        self.fm = file_manager
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(18, 18, 18, 18)
        main_layout.setSpacing(14)

        lbl_title = QLabel("Placement & Career Management")
        lbl_title.setStyleSheet("font-size: 18px; font-weight: bold; color: #1A365D;")
        main_layout.addWidget(lbl_title)

        # Filters Bar
        filter_frame = QFrame()
        filter_frame.setProperty("class", "cardFrame")
        f_layout = QHBoxLayout(filter_frame)
        f_layout.setContentsMargins(12, 10, 12, 10)
        f_layout.setSpacing(12)

        f_layout.addWidget(QLabel("Year:"))
        self.cmb_year = QComboBox()
        self.cmb_year.addItem("All Years", None)
        curr_year = datetime.datetime.now().year
        for y in range(curr_year - 5, curr_year + 6):
            self.cmb_year.addItem(str(y), y)
        self.cmb_year.setCurrentText(str(curr_year))

        f_layout.addWidget(self.cmb_year)

        f_layout.addWidget(QLabel("Month:"))
        self.cmb_month = QComboBox()
        for idx, m in enumerate(MONTH_NAMES):
            self.cmb_month.addItem(m, idx if idx > 0 else None)
        f_layout.addWidget(self.cmb_month)

        f_layout.addWidget(QLabel("Company:"))
        self.txt_company_filter = QLineEdit()
        self.txt_company_filter.setPlaceholderText("Search company name...")
        f_layout.addWidget(self.txt_company_filter)

        btn_filter = QPushButton("Apply Filter")
        btn_filter.setProperty("class", "btnPrimary")
        btn_filter.clicked.connect(self.load_data)
        f_layout.addWidget(btn_filter)

        f_layout.addStretch()
        main_layout.addWidget(filter_frame)

        # Summary Metric Cards
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(12)

        self.card_total_joined = StatCard("TOTAL JOINED STUDENTS", "0")
        self.card_companies = StatCard("TOTAL COMPANIES", "0")
        self.card_avg_salary = StatCard("AVERAGE SALARY", "₹ 0.00")

        cards_layout.addWidget(self.card_total_joined)
        cards_layout.addWidget(self.card_companies)
        cards_layout.addWidget(self.card_avg_salary)

        main_layout.addLayout(cards_layout)

        # Placement Table
        grp_placed = QGroupBox("Student Placement Directory")
        plc_layout = QVBoxLayout(grp_placed)

        self.tbl_placed = QTableWidget(0, 7)
        self.tbl_placed.setHorizontalHeaderLabels([
            "Student ID", "Student Name", "Company", "Position", "Salary", "Joined Date", "Status"
        ])
        h_hdr = self.tbl_placed.horizontalHeader()
        h_hdr.setMinimumSectionSize(80)
        h_hdr.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        h_hdr.setSectionResizeMode(1, QHeaderView.Stretch)
        h_hdr.setSectionResizeMode(2, QHeaderView.Stretch)
        h_hdr.setSectionResizeMode(3, QHeaderView.Interactive)
        h_hdr.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        h_hdr.setSectionResizeMode(5, QHeaderView.ResizeToContents)
        h_hdr.setSectionResizeMode(6, QHeaderView.ResizeToContents)

        self.tbl_placed.setColumnWidth(1, 180)
        self.tbl_placed.setColumnWidth(2, 180)
        self.tbl_placed.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)

        plc_layout.addWidget(self.tbl_placed)
        main_layout.addWidget(grp_placed, 1)

        self.load_data()

    def load_data(self):
        year = self.cmb_year.currentData()
        month = self.cmb_month.currentData()
        company_query = self.txt_company_filter.text()

        p_data = self.db.get_placements_filtered(year, month, company_query)
        
        self.card_total_joined.set_value(str(p_data["total_joined"]))
        self.card_companies.set_value(str(p_data["total_companies"]))
        self.card_avg_salary.set_value(format_currency(p_data["avg_salary"]))

        records = p_data["records"]
        self.tbl_placed.setRowCount(0)

        for row, r in enumerate(records):
            self.tbl_placed.insertRow(row)
            self.tbl_placed.setItem(row, 0, QTableWidgetItem(r["student_id"]))
            self.tbl_placed.setItem(row, 1, QTableWidgetItem(r.get("student_name", "")))
            self.tbl_placed.setItem(row, 2, QTableWidgetItem(r.get("company_name", "")))
            self.tbl_placed.setItem(row, 3, QTableWidgetItem(r.get("position", "")))
            self.tbl_placed.setItem(row, 4, QTableWidgetItem(r.get("salary", "")))
            self.tbl_placed.setItem(row, 5, QTableWidgetItem(r.get("joined_date", "")))
            self.tbl_placed.setItem(row, 6, QTableWidgetItem("Joined"))
