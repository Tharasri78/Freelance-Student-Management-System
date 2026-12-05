import os
import datetime
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QLineEdit,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QGroupBox, QFrame,
    QDialog, QMessageBox
)
from PySide6.QtCore import Qt

from .widgets import StatCard
from ..utils.pdf_generator import PDFGenerator, format_currency

MONTH_NAMES = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December"
]


class PaymentHistoryDialog(QDialog):
    """Clean, column-based Qt dialog displaying a student's full itemized payment history."""
    def __init__(self, student_info, parent=None):
        super().__init__(parent)
        self.student = student_info
        st_name = student_info.get("name", "")
        st_id = student_info.get("student_id", "")
        self.setWindowTitle(f"Payment History - {st_name} ({st_id})")
        self.setStyleSheet("""
            QDialog {
                background-color: #FFFFFF;
            }
            QLabel {
                font-family: 'Segoe UI', Arial, sans-serif;
            }
        """)
        self.setMinimumWidth(820)
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 20, 22, 20)
        layout.setSpacing(14)

        st = self.student
        st_name_upper = st.get("name", "").upper()
        st_id = st.get("student_id", "")
        tot_fee = float(st.get("total_fee", 0.0) or 0.0)
        tot_paid = float(st.get("paid_all_time", st.get("paid_amount", 0.0)) or 0.0)
        bal = float(st.get("balance_all_time", st.get("balance_amount", tot_fee - tot_paid)) or 0.0)
        payments = st.get("payments_all_time", st.get("payments", []))

        # 1. Clean Top Info Banner (Plain Text, NO Cards)
        hdr_box = QFrame()
        hdr_box.setStyleSheet("background-color: #F7FAFC; border: 1px solid #E2E8F0; border-radius: 6px;")
        hdr_layout = QHBoxLayout(hdr_box)
        hdr_layout.setContentsMargins(14, 10, 14, 10)

        lbl_info = QLabel(
            f"<span style='font-size: 15px; font-weight: 800; color: #1A365D;'>Student: {st_name_upper}</span> "
            f"<span style='font-size: 13px; font-weight: 700; color: #2B6CB0;'>({st_id})</span>"
        )
        
        lbl_stats = QLabel(
            f"<span style='font-size: 12px; color: #4A5568;'>Total Fees: <b>{format_currency(tot_fee)}</b></span> &nbsp;&nbsp;|&nbsp;&nbsp; "
            f"<span style='font-size: 12px; color: #2B6CB0;'>Amount Paid: <b>{format_currency(tot_paid)}</b></span> &nbsp;&nbsp;|&nbsp;&nbsp; "
            f"<span style='font-size: 12px; color: #E53E3E;'>Balance Fees: <b>{format_currency(bal)}</b></span>"
        )
        
        hdr_layout.addWidget(lbl_info)
        hdr_layout.addStretch()
        hdr_layout.addWidget(lbl_stats)

        layout.addWidget(hdr_box)

        # 2. Section Subtitle
        lbl_trans_title = QLabel("ITEMIZED PAYMENT HISTORY RECORDS")
        lbl_trans_title.setStyleSheet("font-size: 12px; font-weight: 800; color: #1A365D; letter-spacing: 0.5px;")
        layout.addWidget(lbl_trans_title)

        # 3. Itemized Payment Transactions Table
        # Columns requested: Payment Number | Amount Paid | Payment Date | Payment Mode | Receipt Number | Remarks
        tbl = QTableWidget(0, 6)
        tbl.setHorizontalHeaderLabels([
            "Payment Number", "Amount Paid", "Payment Date", "Payment Mode", "Receipt Number", "Remarks"
        ])
        tbl.horizontalHeader().setStyleSheet("""
            QHeaderView::section {
                background-color: #EDF2F7;
                color: #1A365D;
                font-weight: 700;
                font-size: 12px;
                padding: 6px;
                border: 1px solid #CBD5E0;
            }
        """)
        tbl.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        tbl.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        tbl.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        tbl.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
        tbl.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeToContents)
        tbl.horizontalHeader().setSectionResizeMode(5, QHeaderView.Stretch)
        tbl.setAlternatingRowColors(True)
        tbl.verticalHeader().setVisible(False)
        tbl.verticalHeader().setDefaultSectionSize(38)

        tbl.setRowCount(len(payments))
        for row, p in enumerate(payments):
            # Col 0: Payment Number
            item_pno = QTableWidgetItem(f"Payment {row + 1}")
            item_pno.setTextAlignment(Qt.AlignCenter)
            tbl.setItem(row, 0, item_pno)

            # Col 1: Amount Paid
            tbl.setItem(row, 1, QTableWidgetItem(format_currency(float(p.get("amount", 0.0)))))

            # Col 2: Payment Date
            tbl.setItem(row, 2, QTableWidgetItem(p.get("payment_date", "")))

            # Col 3: Payment Mode
            tbl.setItem(row, 3, QTableWidgetItem(p.get("payment_mode", "")))

            # Col 4: Receipt Number
            tbl.setItem(row, 4, QTableWidgetItem(p.get("receipt_no", "") or "-"))

            # Col 5: Remarks
            tbl.setItem(row, 5, QTableWidgetItem(p.get("remarks", "") or "-"))

        row_height = 36
        header_height = 36
        calculated_height = header_height + (max(len(payments), 1) * row_height) + 12
        tbl.setFixedHeight(min(calculated_height, 300))

        layout.addWidget(tbl)

        # 4. Bottom Close Button Right Aligned
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_close = QPushButton("Close")
        btn_close.setProperty("class", "btnSecondary")
        btn_close.setFixedWidth(110)
        btn_close.clicked.connect(self.accept)
        btn_layout.addWidget(btn_close)

        layout.addLayout(btn_layout)
        self.adjustSize()


class FeesView(QWidget):
    def __init__(self, db_manager, file_manager, parent=None):
        super().__init__(parent)
        self.db = db_manager
        self.fm = file_manager
        self.pdf_gen = PDFGenerator(file_manager, db_manager)
        self.current_students = []
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(14)

        lbl_title = QLabel("Fees & Collections Management")
        lbl_title.setStyleSheet("font-size: 20px; font-weight: 700; color: #1A365D;")
        main_layout.addWidget(lbl_title)

        # Control Bar: Search + Year/Month filter + Generate PDF button
        filter_frame = QFrame()
        filter_frame.setProperty("class", "cardFrame")
        f_layout = QHBoxLayout(filter_frame)
        f_layout.setContentsMargins(14, 10, 14, 10)
        f_layout.setSpacing(12)

        self.txt_search = QLineEdit()
        self.txt_search.setPlaceholderText("Search by Student ID, Name...")
        self.txt_search.textChanged.connect(self.load_fees_data)
        f_layout.addWidget(self.txt_search, 1)

        f_layout.addWidget(QLabel("Year:"))
        self.cmb_year = QComboBox()
        curr_year = datetime.datetime.now().year
        for y in range(curr_year - 5, curr_year + 6):
            self.cmb_year.addItem(str(y))
        self.cmb_year.setCurrentText(str(curr_year))
        self.cmb_year.currentIndexChanged.connect(self.load_fees_data)
        f_layout.addWidget(self.cmb_year)

        f_layout.addWidget(QLabel("Month:"))
        self.cmb_month = QComboBox()
        for i, m in enumerate(MONTH_NAMES, 1):
            self.cmb_month.addItem(m, i)
        self.cmb_month.setCurrentIndex(datetime.datetime.now().month - 1)
        self.cmb_month.currentIndexChanged.connect(self.load_fees_data)
        f_layout.addWidget(self.cmb_month)

        btn_fetch = QPushButton("Generate Report PDF")
        btn_fetch.setProperty("class", "btnPrimary")
        btn_fetch.clicked.connect(self.generate_and_refresh_report)
        f_layout.addWidget(btn_fetch)

        main_layout.addWidget(filter_frame)

        # Top 4 StatCards Grid — "BALANCE FEES" (used term "BALANCE FEES", not "OUTSTANDING FEES")
        grid_cards = QHBoxLayout()
        grid_cards.setSpacing(12)

        self.card_total = StatCard("TOTAL COLLECTION", "₹ 0.00")
        self.card_students = StatCard("STUDENTS WHO PAID", "0")
        self.card_payments = StatCard("NUMBER OF PAYMENTS", "0")
        self.card_outstanding = StatCard("BALANCE FEES", "₹ 0.00")

        grid_cards.addWidget(self.card_total)
        grid_cards.addWidget(self.card_students)
        grid_cards.addWidget(self.card_payments)
        grid_cards.addWidget(self.card_outstanding)

        main_layout.addLayout(grid_cards)

        # ── Clean Single Master Student Fees Table (NO Bottom Cards) ──────────
        grp_table = QGroupBox("Student Fees Directory & Payment Records")
        tbl_layout = QVBoxLayout(grp_table)
        tbl_layout.setContentsMargins(10, 10, 10, 10)

        # Headers requested: | Student ID | Student Name | Total Fees | Amount Paid | Balance Fees | Payment History |
        self.tbl_report = QTableWidget(0, 6)
        self.tbl_report.setHorizontalHeaderLabels([
            "Student ID", "Student Name", "Total Fees", "Amount Paid", "Balance Fees", "Payment History"
        ])
        
        h_hdr = self.tbl_report.horizontalHeader()
        h_hdr.setStyleSheet("""
            QHeaderView::section {
                background-color: #1A365D;
                color: #FFFFFF;
                font-weight: 700;
                font-size: 13px;
                padding: 8px;
                border: 1px solid #2B6CB0;
            }
        """)
        h_hdr.setMinimumSectionSize(90)
        h_hdr.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        h_hdr.setSectionResizeMode(1, QHeaderView.Stretch)
        h_hdr.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        h_hdr.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        h_hdr.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        h_hdr.setSectionResizeMode(5, QHeaderView.ResizeToContents)

        self.tbl_report.setColumnWidth(1, 240)
        self.tbl_report.setAlternatingRowColors(True)
        self.tbl_report.verticalHeader().setDefaultSectionSize(44)
        self.tbl_report.cellDoubleClicked.connect(self.on_cell_double_clicked)

        tbl_layout.addWidget(self.tbl_report)
        main_layout.addWidget(grp_table, 1)

        self.load_fees_data()

    def load_monthly_report(self):
        """Backward-compatible entry point called from main_window."""
        self.load_fees_data()

    def load_fees_data(self):
        year = int(self.cmb_year.currentText())
        month = self.cmb_month.currentData()
        search_q = self.txt_search.text().strip()

        report_data = self.db.get_monthly_fee_report(year, month)
        
        self.card_total.set_value(format_currency(report_data["total_collection"]))
        self.card_students.set_value(str(report_data["students_paid_count"]))
        self.card_payments.set_value(str(report_data["num_payments"]))
        self.card_outstanding.set_value(format_currency(report_data["outstanding_fees"]))

        # Fetch all students sorted by student_id DESC
        all_students = self.db.get_all_students(search_q)
        self.current_students = all_students

        self.tbl_report.setRowCount(0)
        
        for row, st in enumerate(all_students):
            self.tbl_report.insertRow(row)
            st_id = st["student_id"]
            st_name = st.get("name", "")
            tot_fee = float(st.get("total_fee", 0.0) or 0.0)
            paid = float(st.get("paid_amount", 0.0) or 0.0)
            bal = tot_fee - paid

            # Col 0: Student ID
            item_id = QTableWidgetItem(st_id)
            item_id.setTextAlignment(Qt.AlignCenter)
            self.tbl_report.setItem(row, 0, item_id)

            # Col 1: Student Name
            item_name = QTableWidgetItem(st_name)
            item_name.setToolTip(st_name)
            self.tbl_report.setItem(row, 1, item_name)

            # Col 2: Total Fees
            item_tot = QTableWidgetItem(format_currency(tot_fee))
            item_tot.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.tbl_report.setItem(row, 2, item_tot)

            # Col 3: Amount Paid
            item_paid = QTableWidgetItem(format_currency(paid))
            item_paid.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.tbl_report.setItem(row, 3, item_paid)

            # Col 4: Balance Fees
            item_bal = QTableWidgetItem(format_currency(bal))
            item_bal.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            if bal > 0:
                item_bal.setForeground(Qt.red)
            self.tbl_report.setItem(row, 4, item_bal)

            # Col 5: Payment History Action Button -> "View Payment History"
            btn_history = QPushButton("View Payment History")
            btn_history.setProperty("class", "btnPrimary")
            btn_history.setStyleSheet("padding: 5px 12px; font-size: 12px; font-weight: 600; min-width: 140px;")
            st_data = st
            btn_history.clicked.connect(lambda _, s=st_data: self.open_payment_history_dialog(s))
            self.tbl_report.setCellWidget(row, 5, btn_history)

    def on_cell_double_clicked(self, row, col):
        if 0 <= row < len(self.current_students):
            st = self.current_students[row]
            self.open_payment_history_dialog(st)

    def open_payment_history_dialog(self, student_info):
        st_id = student_info["student_id"]
        st = self.db.get_student_by_id(st_id)
        if st:
            st["payments_all_time"] = self.db.get_fee_payments(st_id)
            dlg = PaymentHistoryDialog(st, self)
            dlg.exec()

    def generate_and_refresh_report(self):
        self.load_fees_data()
        year = int(self.cmb_year.currentText())
        month = self.cmb_month.currentData()
        try:
            pdf_path = self.pdf_gen.generate_monthly_fee_report_pdf(year, month)
            reply = QMessageBox.question(
                self,
                "Report PDF Generated",
                f"Monthly Fee Collection Report PDF successfully created at:\n\n{pdf_path}\n\nDo you want to open the PDF report now?",
                QMessageBox.Yes | QMessageBox.No
            )
            if reply == QMessageBox.Yes and os.path.exists(pdf_path):
                os.startfile(pdf_path)
        except Exception as e:
            QMessageBox.critical(self, "PDF Generation Error", f"Failed to generate report PDF:\n{e}")
