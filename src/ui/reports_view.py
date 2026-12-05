import os
import datetime
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
    QHeaderView, QGroupBox, QComboBox, QFrame, QPushButton, QMessageBox,
    QScrollArea, QSizePolicy
)
from PySide6.QtCore import Qt

from ..utils.pdf_generator import PDFGenerator, format_currency

class ReportsView(QWidget):
    def __init__(self, db_manager, file_manager, parent=None):
        super().__init__(parent)
        self.db = db_manager
        self.fm = file_manager
        self.pdf_gen = PDFGenerator(file_manager, db_manager)
        self.init_ui()

    def init_ui(self):
        # Top-level layout with zero margins containing a QScrollArea
        top_layout = QVBoxLayout(self)
        top_layout.setContentsMargins(0, 0, 0, 0)
        top_layout.setSpacing(0)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.NoFrame)
        scroll_area.setStyleSheet("QScrollArea { background-color: #F8FAFC; border: none; }")

        content_widget = QWidget()
        content_widget.setStyleSheet("background-color: #F8FAFC;")
        main_layout = QVBoxLayout(content_widget)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(20)

        # Header Bar & Analytics Year Selector
        header_layout = QHBoxLayout()
        lbl_title = QLabel("Reports & Analytics")
        lbl_title.setStyleSheet("font-size: 20px; font-weight: bold; color: #1A365D;")
        
        header_layout.addWidget(lbl_title)
        header_layout.addStretch()

        lbl_year = QLabel("Analytics Year:")
        lbl_year.setStyleSheet("font-weight: 600; color: #2D3748; font-size: 13px;")
        header_layout.addWidget(lbl_year)

        self.cmb_year = QComboBox()
        curr_year = datetime.datetime.now().year
        for y in range(curr_year - 5, curr_year + 6):
            self.cmb_year.addItem(str(y))
        self.cmb_year.setCurrentText(str(curr_year))
        self.cmb_year.currentIndexChanged.connect(self.load_reports)
        header_layout.addWidget(self.cmb_year)

        btn_pdf = QPushButton("Export Full Year PDF Report")
        btn_pdf.setProperty("class", "btnPrimary")
        btn_pdf.clicked.connect(self.export_pdf_report)
        header_layout.addWidget(btn_pdf)

        main_layout.addLayout(header_layout)

        # 1. MONTHLY FEE COLLECTION Table (All 12 Months)
        grp_fee = QGroupBox("MONTHLY FEE COLLECTION (Based on Payment Date)")
        grp_fee.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                font-size: 14px;
                color: #1A365D;
                border: 1px solid #E2E8F0;
                border-radius: 8px;
                margin-top: 6px;
                padding-top: 16px;
                background-color: #FFFFFF;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 14px;
                padding: 0 6px;
                background-color: #FFFFFF;
            }
        """)
        f_layout = QVBoxLayout(grp_fee)
        f_layout.setContentsMargins(14, 14, 14, 14)
        f_layout.setSpacing(10)

        self.tbl_fees = QTableWidget(12, 4)
        self.tbl_fees.setHorizontalHeaderLabels(["MONTH", "TOTAL FEES COLLECTED", "STUDENTS PAID", "NUMBER OF PAYMENTS"])
        self.tbl_fees.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self._setup_table_sizing(self.tbl_fees)
        f_layout.addWidget(self.tbl_fees)

        # Bottom Summary Banner for Fees
        self.lbl_fee_summary = QLabel("TOTAL YEAR COLLECTION: ₹0.00  |  TOTAL STUDENTS WHO PAID: 0  |  TOTAL NUMBER OF PAYMENTS: 0")
        self.lbl_fee_summary.setStyleSheet("""
            background-color: #EBF8FF;
            color: #2B6CB0;
            font-size: 13px;
            font-weight: bold;
            padding: 10px 14px;
            border-radius: 6px;
            border: 1px solid #BEE3F8;
        """)
        f_layout.addWidget(self.lbl_fee_summary)

        main_layout.addWidget(grp_fee)

        # 2. MONTHLY STUDENTS JOINED Table (All 12 Months — Based on Registration Date)
        grp_reg = QGroupBox("MONTHLY STUDENTS JOINED")
        grp_reg.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                font-size: 14px;
                color: #1A365D;
                border: 1px solid #E2E8F0;
                border-radius: 8px;
                margin-top: 6px;
                padding-top: 16px;
                background-color: #FFFFFF;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 14px;
                padding: 0 6px;
                background-color: #FFFFFF;
            }
        """)
        p_layout = QVBoxLayout(grp_reg)
        p_layout.setContentsMargins(14, 14, 14, 14)
        p_layout.setSpacing(10)

        lbl_sub = QLabel("Based on Student Registration Date (students.app_date)")
        lbl_sub.setStyleSheet("color: #718096; font-size: 11.5px; font-weight: 600;")
        p_layout.addWidget(lbl_sub)

        self.tbl_registration = QTableWidget(12, 2)
        self.tbl_registration.setHorizontalHeaderLabels(["MONTH", "NEW STUDENTS REGISTERED"])
        self.tbl_registration.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self._setup_table_sizing(self.tbl_registration)
        p_layout.addWidget(self.tbl_registration)

        # Bottom Summary Banner for Registrations
        self.lbl_reg_summary = QLabel("TOTAL NEW STUDENTS REGISTERED THIS YEAR: 0")
        self.lbl_reg_summary.setStyleSheet("""
            background-color: #E6FFFA;
            color: #234E52;
            font-size: 13px;
            font-weight: bold;
            padding: 10px 14px;
            border-radius: 6px;
            border: 1px solid #B2F5EA;
        """)
        p_layout.addWidget(self.lbl_reg_summary)

        main_layout.addWidget(grp_reg)

        # 3. MONTHLY PLACEMENTS Table (All 12 Months — Based on Placement Joined Date)
        grp_plc = QGroupBox("MONTHLY PLACEMENTS")
        grp_plc.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                font-size: 14px;
                color: #1A365D;
                border: 1px solid #E2E8F0;
                border-radius: 8px;
                margin-top: 6px;
                padding-top: 16px;
                background-color: #FFFFFF;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 14px;
                padding: 0 6px;
                background-color: #FFFFFF;
            }
        """)
        plc_layout = QVBoxLayout(grp_plc)
        plc_layout.setContentsMargins(14, 14, 14, 14)
        plc_layout.setSpacing(10)

        lbl_plc_sub = QLabel("Based on Company Joined Date when Joined = 'Yes'")
        lbl_plc_sub.setStyleSheet("color: #718096; font-size: 11.5px; font-weight: 600;")
        plc_layout.addWidget(lbl_plc_sub)

        self.tbl_placement = QTableWidget(12, 2)
        self.tbl_placement.setHorizontalHeaderLabels(["MONTH", "PLACEMENTS"])
        self.tbl_placement.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self._setup_table_sizing(self.tbl_placement)
        plc_layout.addWidget(self.tbl_placement)

        # Bottom Summary Banner for Placements
        self.lbl_plc_summary = QLabel("TOTAL STUDENTS PLACED THIS YEAR: 0")
        self.lbl_plc_summary.setStyleSheet("""
            background-color: #EBF8FF;
            color: #2B6CB0;
            font-size: 13px;
            font-weight: bold;
            padding: 10px 14px;
            border-radius: 6px;
            border: 1px solid #BEE3F8;
        """)
        plc_layout.addWidget(self.lbl_plc_summary)

        main_layout.addWidget(grp_plc)

        scroll_area.setWidget(content_widget)
        top_layout.addWidget(scroll_area)

        self.load_reports()

    def _setup_table_sizing(self, table, num_rows=12, row_height=32):
        table.verticalHeader().setVisible(False)
        table.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        table.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        table.setSelectionMode(QTableWidget.NoSelection)
        table.setEditTriggers(QTableWidget.NoEditTriggers)
        table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        
        header_height = 36
        table.horizontalHeader().setFixedHeight(header_height)
        
        for r in range(num_rows):
            table.setRowHeight(r, row_height)
            
        total_height = header_height + (num_rows * row_height) + 6
        table.setFixedHeight(total_height)

    def load_reports(self):
        year = int(self.cmb_year.currentText())

        # 1. Load Fee Analytics (12 Months + Year Totals)
        fee_analytics = self.db.get_all_12_months_fee_analytics(year)
        self.tbl_fees.setRowCount(12)

        for row, item in enumerate(fee_analytics["months"]):
            self.tbl_fees.setItem(row, 0, QTableWidgetItem(item["month"]))
            self.tbl_fees.setItem(row, 1, QTableWidgetItem(format_currency(item["total_collection"])))
            self.tbl_fees.setItem(row, 2, QTableWidgetItem(str(item["students_paid"])))
            self.tbl_fees.setItem(row, 3, QTableWidgetItem(str(item["num_payments"])))
            self.tbl_fees.setRowHeight(row, 32)

        self.lbl_fee_summary.setText(
            f"TOTAL YEAR COLLECTION: {format_currency(fee_analytics['total_year_collection'])}  |  "
            f"TOTAL STUDENTS WHO PAID: {fee_analytics['total_students_paid']}  |  "
            f"TOTAL NUMBER OF PAYMENTS: {fee_analytics['total_num_payments']}"
        )

        # 2. Load Student Registration Analytics (12 Months + Year Totals)
        reg_analytics = self.db.get_all_12_months_student_registration_analytics(year)
        self.tbl_registration.setRowCount(12)

        for row, item in enumerate(reg_analytics["months"]):
            self.tbl_registration.setItem(row, 0, QTableWidgetItem(item["month"]))
            self.tbl_registration.setItem(row, 1, QTableWidgetItem(str(item["students_registered"])))
            self.tbl_registration.setRowHeight(row, 32)

        self.lbl_reg_summary.setText(
            f"TOTAL NEW STUDENTS REGISTERED THIS YEAR: {reg_analytics['total_students_registered']}"
        )

        # 3. Load Placement Analytics (12 Months + Year Totals)
        plc_analytics = self.db.get_all_12_months_placement_analytics(year)
        self.tbl_placement.setRowCount(12)

        for row, item in enumerate(plc_analytics["months"]):
            self.tbl_placement.setItem(row, 0, QTableWidgetItem(item["month"]))
            self.tbl_placement.setItem(row, 1, QTableWidgetItem(str(item["students_joined"])))
            self.tbl_placement.setRowHeight(row, 32)

        self.lbl_plc_summary.setText(
            f"TOTAL STUDENTS PLACED THIS YEAR: {plc_analytics['total_students_joined']}"
        )

    def export_pdf_report(self):
        year = int(self.cmb_year.currentText())
        try:
            pdf_path = self.pdf_gen.generate_annual_analytics_report_pdf(year)
            reply = QMessageBox.question(
                self,
                "Report PDF Generated",
                f"Annual Analytics Report PDF successfully created at:\n\n{pdf_path}\n\nDo you want to open the PDF now?",
                QMessageBox.Yes | QMessageBox.No
            )
            if reply == QMessageBox.Yes and os.path.exists(pdf_path):
                os.startfile(pdf_path)
        except Exception as e:
            QMessageBox.critical(self, "PDF Generation Error", f"Failed to generate report PDF:\n{e}")
