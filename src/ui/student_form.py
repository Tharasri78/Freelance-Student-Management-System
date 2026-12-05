import os
import re
from typing import Dict, Any, Optional
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QFormLayout, QLabel,
    QLineEdit, QComboBox, QTextEdit, QPushButton, QTabWidget, QTableWidget,
    QTableWidgetItem, QMessageBox, QFileDialog, QGroupBox, QHeaderView, QFrame,
    QScrollArea, QSizePolicy, QSpacerItem
)
from PySide6.QtCore import Qt, Signal, QDate
from PySide6.QtWidgets import QAbstractScrollArea
from PySide6.QtGui import QIntValidator, QRegularExpressionValidator
from PySide6.QtCore import QRegularExpression

from .widgets import SafeDateEdit, SinglePhotoBox
from ..utils.pdf_generator import format_currency, PDFGenerator
from ..utils.printer import print_pdf_file

COURSES_LIST = [
    "Normal",
    "Advanced",
    "CNC Machinist",
    "Mastercam Lathe",
    "Mastercam Mill",
    "Mastercam Lathe & Mill",
    "CNC Lathe",
    "CNC Machining Centre",
    "Both"
]

BRANCH_OPTIONS = ["CNC Lathe", "CNC Machining Centre", "Both"]
BATCH_PREF_OPTIONS = ["Full Time", "Part Time", "Weekend"]
PAY_PREF_OPTIONS = ["Lumpsum", "Installment", "Reg-Fee"]

DOCUMENT_TYPES = [
    "Aadhaar",
    "Biodata",
    "Educational Certificate",
    "ID Proof",
    "Experience Certificate",
    "CNC Certificate",
    "Company Agreement 1",
    "Company Agreement 2",
    "Company Agreement 3",
    "Other Documents"
]


def _set_combo_text(combo: QComboBox, value: str):
    """Set combo to value, or index 0 if value not found (safe for old free-text data)."""
    idx = combo.findText(value, Qt.MatchFixedString)
    if idx >= 0:
        combo.setCurrentIndex(idx)
    else:
        # Old free-text data: try to match partially, otherwise keep index 0
        for i in range(combo.count()):
            if combo.itemText(i).lower() in value.lower() or value.lower() in combo.itemText(i).lower():
                combo.setCurrentIndex(i)
                return
        combo.setCurrentIndex(0)


class StudentFormWidget(QWidget):
    saved_successfully = Signal(str)

    def __init__(self, db_manager, file_manager, parent=None):
        super().__init__(parent)
        self.db = db_manager
        self.fm = file_manager
        self.pdf_gen = PDFGenerator(self.fm, self.db)
        
        self.current_student_id = None
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(10)

        # Action Header Bar
        action_bar = QHBoxLayout()
        self.lbl_title = QLabel("Register New Student")
        self.lbl_title.setStyleSheet("font-size: 16px; font-weight: bold; color: #1A365D;")
        
        self.lbl_student_id = QLabel("")
        self.lbl_student_id.setStyleSheet("font-size: 14px; font-weight: bold; color: #2B6CB0;")
        
        action_bar.addWidget(self.lbl_title)
        action_bar.addWidget(self.lbl_student_id)
        action_bar.addStretch()

        self.btn_save = QPushButton("Save Student")
        self.btn_save.setProperty("class", "btnPrimary")
        self.btn_save.clicked.connect(self.save_student_data)

        self.btn_pdf = QPushButton("Save PDF")
        self.btn_pdf.setProperty("class", "btnSecondary")
        self.btn_pdf.clicked.connect(self.generate_pdf)

        self.btn_print = QPushButton("Print Record")
        self.btn_print.setProperty("class", "btnSecondary")
        self.btn_print.clicked.connect(self.print_record)

        self.btn_new = QPushButton("New Registration")
        self.btn_new.setProperty("class", "btnSecondary")
        self.btn_new.clicked.connect(self.clear_form)

        action_bar.addWidget(self.btn_save)
        action_bar.addWidget(self.btn_pdf)
        action_bar.addWidget(self.btn_print)
        action_bar.addWidget(self.btn_new)
        
        main_layout.addLayout(action_bar)

        # Tab Widget
        self.tabs = QTabWidget()
        
        self.tab_details = QWidget()
        self.tab_fees = QWidget()
        self.tab_hostel = QWidget()
        self.tab_documents = QWidget()
        self.tab_training = QWidget()
        self.tab_review = QWidget()
        self.tab_placement = QWidget()

        self.setup_details_tab()
        self.setup_fees_tab()
        self.setup_hostel_tab()
        self.setup_documents_tab()
        self.setup_training_tab()
        self.setup_review_tab()
        self.setup_placement_tab()

        self.tabs.addTab(self.tab_details, "Student Details")
        self.tabs.addTab(self.tab_fees, "Fees")
        self.tabs.addTab(self.tab_hostel, "Hostel")
        self.tabs.addTab(self.tab_documents, "Documents")
        self.tabs.addTab(self.tab_training, "Training & Certificate")
        self.tabs.addTab(self.tab_review, "Course Review")
        self.tabs.addTab(self.tab_placement, "Interview & Placement")

        profile_scroll = QScrollArea()
        profile_scroll.setWidgetResizable(True)
        profile_scroll.setSizeAdjustPolicy(QAbstractScrollArea.AdjustIgnored)
        profile_scroll.setMinimumWidth(0)
        profile_scroll.setFrameShape(QFrame.NoFrame)
        profile_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        profile_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.tabs.setMinimumWidth(0)
        profile_scroll.setWidget(self.tabs)
        main_layout.addWidget(profile_scroll, 1)

    # ── 1. Student Details Tab ────────────────────────────────────────────────
    def setup_details_tab(self):
        layout = QHBoxLayout(self.tab_details)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(16)

        form_layout = QGridLayout()
        form_layout.setSpacing(8)
        form_layout.setColumnStretch(1, 1)
        form_layout.setColumnStretch(3, 1)

        self.txt_app_no = QLineEdit()
        self.dt_app_date = SafeDateEdit()
        self.txt_batch_no = QLineEdit()
        
        self.txt_name = QLineEdit()
        self.txt_father_name = QLineEdit()
        
        self.cmb_sex = QComboBox()
        self.cmb_sex.addItems(["Male", "Female", "Other"])
        
        self.dt_dob = SafeDateEdit(is_dob=True)
        
        self.txt_mobile = QLineEdit()
        self.txt_mobile.setMaxLength(10)
        num_validator = QRegularExpressionValidator(QRegularExpression("^[0-9]*$"))
        self.txt_mobile.setValidator(num_validator)
        
        self.txt_email = QLineEdit()
        self.txt_education = QLineEdit()
        
        self.cmb_course = QComboBox()
        self.cmb_course.addItems(COURSES_LIST)
        
        # ── NEW DROPDOWNS ──────────────────────────────────────────────
        self.cmb_branch = QComboBox()
        self.cmb_branch.addItems(BRANCH_OPTIONS)

        self.cmb_batch_pref = QComboBox()
        self.cmb_batch_pref.addItems(BATCH_PREF_OPTIONS)

        self.cmb_hostel_fac = QComboBox()
        self.cmb_hostel_fac.addItems(["No", "Yes"])

        self.cmb_pay_pref = QComboBox()
        self.cmb_pay_pref.addItems(PAY_PREF_OPTIONS)
        # ──────────────────────────────────────────────────────────────

        self.txt_address = QTextEdit()
        self.txt_address.setMaximumHeight(65)

        row = 0
        form_layout.addWidget(QLabel("Application No:"), row, 0)
        form_layout.addWidget(self.txt_app_no, row, 1)
        form_layout.addWidget(QLabel("Application Date:"), row, 2)
        form_layout.addWidget(self.dt_app_date, row, 3)

        row += 1
        form_layout.addWidget(QLabel("Batch Number:"), row, 0)
        form_layout.addWidget(self.txt_batch_no, row, 1)
        form_layout.addWidget(QLabel("Student Name:"), row, 2)
        form_layout.addWidget(self.txt_name, row, 3)

        row += 1
        form_layout.addWidget(QLabel("Father / Guardian:"), row, 0)
        form_layout.addWidget(self.txt_father_name, row, 1)
        form_layout.addWidget(QLabel("Sex:"), row, 2)
        form_layout.addWidget(self.cmb_sex, row, 3)

        row += 1
        form_layout.addWidget(QLabel("Date of Birth:"), row, 0)
        form_layout.addWidget(self.dt_dob, row, 1)
        form_layout.addWidget(QLabel("Mobile (10 Digits):"), row, 2)
        form_layout.addWidget(self.txt_mobile, row, 3)

        row += 1
        form_layout.addWidget(QLabel("Email:"), row, 0)
        form_layout.addWidget(self.txt_email, row, 1)
        form_layout.addWidget(QLabel("Education:"), row, 2)
        form_layout.addWidget(self.txt_education, row, 3)

        row += 1
        form_layout.addWidget(QLabel("Course Preferred:"), row, 0)
        form_layout.addWidget(self.cmb_course, row, 1)
        form_layout.addWidget(QLabel("Branch Preferred:"), row, 2)
        form_layout.addWidget(self.cmb_branch, row, 3)

        row += 1
        form_layout.addWidget(QLabel("Batch Preferred:"), row, 0)
        form_layout.addWidget(self.cmb_batch_pref, row, 1)
        form_layout.addWidget(QLabel("Hostel Facility:"), row, 2)
        form_layout.addWidget(self.cmb_hostel_fac, row, 3)

        row += 1
        form_layout.addWidget(QLabel("Payment Preference:"), row, 0)
        form_layout.addWidget(self.cmb_pay_pref, row, 1)

        row += 1
        form_layout.addWidget(QLabel("Postal Address:"), row, 0)
        form_layout.addWidget(self.txt_address, row, 1, 1, 3)

        layout.addLayout(form_layout, 1)

        # Single Student Photo widget
        photo_layout = QVBoxLayout()
        photo_layout.addWidget(QLabel("Student Photo:"))
        self.photo_widget = SinglePhotoBox()
        photo_layout.addWidget(self.photo_widget)
        photo_layout.addStretch()
        
        layout.addLayout(photo_layout)

    # ── 2. Fees Tab ───────────────────────────────────────────────────────────
    def setup_fees_tab(self):
        layout = QVBoxLayout(self.tab_fees)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(10)

        # Summary Group
        summary_group = QGroupBox("Student Training Fee Summary")
        sum_layout = QHBoxLayout(summary_group)
        
        self.txt_total_fee = QLineEdit("0")
        num_val = QRegularExpressionValidator(QRegularExpression("^[0-9.]*$"))
        self.txt_total_fee.setValidator(num_val)
        self.txt_total_fee.textChanged.connect(self.recalculate_fee_balance)

        self.lbl_paid_amount = QLabel("₹ 0.00")
        self.lbl_paid_amount.setStyleSheet("font-size: 15px; font-weight: bold; color: #2B6CB0;")
        
        self.lbl_fee_balance = QLabel("₹ 0.00")
        self.lbl_fee_balance.setStyleSheet("font-size: 15px; font-weight: bold; color: #E53E3E;")

        sum_layout.addWidget(QLabel("TOTAL TRAINING FEES (₹):"))
        sum_layout.addWidget(self.txt_total_fee)
        sum_layout.addSpacing(16)
        sum_layout.addWidget(QLabel("TOTAL PAID:"))
        sum_layout.addWidget(self.lbl_paid_amount)
        sum_layout.addSpacing(16)
        sum_layout.addWidget(QLabel("BALANCE:"))
        sum_layout.addWidget(self.lbl_fee_balance)
        sum_layout.addStretch()

        layout.addWidget(summary_group)

        # Payment Recording Entry
        pay_entry_group = QGroupBox("Record New Payment Transaction")
        entry_layout = QHBoxLayout(pay_entry_group)

        self.dt_pay_date = SafeDateEdit()
        self.txt_pay_amount = QLineEdit()
        self.txt_pay_amount.setPlaceholderText("Amount ₹")
        self.txt_pay_amount.setValidator(num_val)

        self.cmb_pay_mode = QComboBox()
        self.cmb_pay_mode.addItems(["Cash", "UPI", "Bank Transfer", "Card", "Other"])

        self.txt_receipt_no = QLineEdit()
        self.txt_receipt_no.setPlaceholderText("Receipt No")

        self.txt_pay_remarks = QLineEdit()
        self.txt_pay_remarks.setPlaceholderText("Remarks")

        self.btn_add_payment = QPushButton("Add Payment Entry")
        self.btn_add_payment.setProperty("class", "btnPrimary")
        self.btn_add_payment.clicked.connect(self.add_payment_clicked)

        entry_layout.addWidget(QLabel("Date:"))
        entry_layout.addWidget(self.dt_pay_date)
        entry_layout.addWidget(self.txt_pay_amount)
        entry_layout.addWidget(self.cmb_pay_mode)
        entry_layout.addWidget(self.txt_receipt_no)
        entry_layout.addWidget(self.txt_pay_remarks)
        entry_layout.addWidget(self.btn_add_payment)

        layout.addWidget(pay_entry_group)

        # Payment History Table
        layout.addWidget(QLabel("PAYMENT HISTORY:"))
        self.tbl_payments = QTableWidget(0, 6)
        self.tbl_payments.setHorizontalHeaderLabels(["Date", "Month", "Amount", "Mode", "Receipt No", "Remarks"])
        self.tbl_payments.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(self.tbl_payments, 1)

    # ── 3. Hostel Tab ─────────────────────────────────────────────────────────
    def setup_hostel_tab(self):
        layout = QVBoxLayout(self.tab_hostel)
        layout.setContentsMargins(14, 14, 14, 14)
        
        grp = QGroupBox("Hostel Accommodation Details (Kept separate from Training Fees)")
        f_layout = QFormLayout(grp)

        self.cmb_hostel_req = QComboBox()
        self.cmb_hostel_req.addItems(["No", "Yes"])
        self.dt_hostel_join = SafeDateEdit()
        
        self.txt_hostel_fee = QLineEdit("0")
        self.txt_hostel_paid = QLineEdit("0")
        self.dt_hostel_last_pay = SafeDateEdit()
        self.txt_hostel_remarks = QTextEdit()
        self.txt_hostel_remarks.setMaximumHeight(80)

        f_layout.addRow("Hostel Required:", self.cmb_hostel_req)
        f_layout.addRow("Hostel Joining Date:", self.dt_hostel_join)
        f_layout.addRow("Hostel Fee (₹):", self.txt_hostel_fee)
        f_layout.addRow("Hostel Paid (₹):", self.txt_hostel_paid)
        f_layout.addRow("Last Payment Date:", self.dt_hostel_last_pay)
        f_layout.addRow("Remarks:", self.txt_hostel_remarks)

        layout.addWidget(grp)
        layout.addStretch()

    # ── 4. Document Management Tab ────────────────────────────────────────────
    def setup_documents_tab(self):
        layout = QVBoxLayout(self.tab_documents)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(10)

        lbl_desc = QLabel("Manage Student Documents & Academic Records (Supports Multiple Files per Category):")
        lbl_desc.setStyleSheet("font-size: 13px; font-weight: bold; color: #1A365D;")
        layout.addWidget(lbl_desc)

        # 3 columns: S.No | Document Type + File List | Upload Action
        self.tbl_docs = QTableWidget(len(DOCUMENT_TYPES), 3)
        self.tbl_docs.setHorizontalHeaderLabels(["S.No", "Document Type", "Files & Actions"])

        h_header = self.tbl_docs.horizontalHeader()
        h_header.setMinimumSectionSize(50)
        h_header.setSectionResizeMode(0, QHeaderView.Fixed)
        h_header.setSectionResizeMode(1, QHeaderView.Interactive)
        h_header.setSectionResizeMode(2, QHeaderView.Stretch)

        self.tbl_docs.setColumnWidth(0, 48)
        self.tbl_docs.setColumnWidth(1, 230)
        self.tbl_docs.setColumnWidth(2, 700)
        self.tbl_docs.verticalHeader().setVisible(False)
        self.tbl_docs.verticalHeader().setDefaultSectionSize(44)
        self.tbl_docs.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.tbl_docs.setAlternatingRowColors(True)

        self.doc_file_paths = {}
        layout.addWidget(self.tbl_docs, 1)
        self.update_doc_table_view()

    # ── 5. Training & Certificate Tab ─────────────────────────────────────────
    def setup_training_tab(self):
        layout = QVBoxLayout(self.tab_training)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(12)

        t_group = QGroupBox("Training Course Status")
        t_layout = QFormLayout(t_group)

        self.dt_course_start = SafeDateEdit()
        self.dt_course_end = SafeDateEdit()
        
        self.cmb_status = QComboBox()
        self.cmb_status.addItems(["Active", "Completed", "Discontinued", "On Hold"])

        t_layout.addRow("Course Start Date:", self.dt_course_start)
        t_layout.addRow("Course Completion Date:", self.dt_course_end)
        t_layout.addRow("Status:", self.cmb_status)

        layout.addWidget(t_group)

        c_group = QGroupBox("Certificate Details")
        c_layout = QFormLayout(c_group)

        self.cmb_cert_issued = QComboBox()
        self.cmb_cert_issued.addItems(["No", "Yes"])

        self.dt_cert_date = SafeDateEdit()
        self.txt_cert_no = QLineEdit()

        cert_file_layout = QHBoxLayout()
        self.txt_cert_file = QLineEdit()
        self.txt_cert_file.setReadOnly(True)
        btn_browse_cert = QPushButton("Upload Copy")
        btn_browse_cert.clicked.connect(self.browse_cert_copy)
        cert_file_layout.addWidget(self.txt_cert_file)
        cert_file_layout.addWidget(btn_browse_cert)

        c_layout.addRow("Certificate Issued:", self.cmb_cert_issued)
        c_layout.addRow("Certificate Issue Date:", self.dt_cert_date)
        c_layout.addRow("Certificate Number:", self.txt_cert_no)
        c_layout.addRow("Certificate Copy:", cert_file_layout)

        layout.addWidget(c_group)
        layout.addStretch()

    # ── 6. Course Review Tab ──────────────────────────────────────────────────
    def setup_review_tab(self):
        layout = QVBoxLayout(self.tab_review)
        layout.setContentsMargins(14, 14, 14, 14)

        grp = QGroupBox("Course Review Feedback")
        f_layout = QFormLayout(grp)

        self.cmb_review_posted = QComboBox()
        self.cmb_review_posted.addItems(["No", "Yes"])
        self.dt_review_date = SafeDateEdit()

        self.cmb_platform = QComboBox()
        self.cmb_platform.addItems(["Google", "Facebook", "Justdial", "Other"])

        self.txt_review_link = QLineEdit()
        self.txt_review_remarks = QTextEdit()
        self.txt_review_remarks.setMaximumHeight(80)

        f_layout.addRow("Review Posted:", self.cmb_review_posted)
        f_layout.addRow("Review Date:", self.dt_review_date)
        f_layout.addRow("Platform:", self.cmb_platform)
        f_layout.addRow("Review Link:", self.txt_review_link)
        f_layout.addRow("Remarks:", self.txt_review_remarks)

        layout.addWidget(grp)
        layout.addStretch()

    # ── 7. Interview & Placement Tab — 3 Professional Company Cards ───────────
    def setup_placement_tab(self):
        # Outer layout with scroll area so cards never clip
        outer_layout = QVBoxLayout(self.tab_placement)
        outer_layout.setContentsMargins(0, 0, 0, 0)
        outer_layout.setSpacing(0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        scroll_content = QWidget()
        content_layout = QVBoxLayout(scroll_content)
        content_layout.setContentsMargins(14, 14, 14, 14)
        content_layout.setSpacing(16)

        self.company_widgets = {}

        COMPANY_CARD_STYLE = """
            QGroupBox {
                font-size: 13px;
                font-weight: 700;
                color: #1A365D;
                border: 2px solid #BEE3F8;
                border-radius: 10px;
                margin-top: 10px;
                padding-top: 8px;
                background-color: #F0F7FF;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 14px;
                padding: 0 8px;
                background-color: #2B6CB0;
                color: #FFFFFF;
                border-radius: 4px;
            }
        """

        for c_num in [1, 2, 3]:
            grp = QGroupBox(f"Company Placement {c_num}")
            grp.setStyleSheet(COMPANY_CARD_STYLE)
            f_layout = QFormLayout(grp)
            f_layout.setContentsMargins(12, 16, 12, 12)
            f_layout.setSpacing(8)

            cmb_interview = QComboBox()
            cmb_interview.addItems(["No", "Yes"])

            dt_interview = SafeDateEdit()

            txt_company = QLineEdit()
            txt_company.setPlaceholderText("Enter company name...")

            txt_result = QLineEdit()
            txt_result.setPlaceholderText("Selected, Pending, Rejected, etc.")

            cmb_joined = QComboBox()
            cmb_joined.addItems(["No", "Yes"])

            dt_joined = SafeDateEdit()

            txt_salary = QLineEdit()
            txt_salary.setPlaceholderText("e.g. 20000")

            txt_pos = QLineEdit()
            txt_pos.setPlaceholderText("e.g. CNC Operator / Programmer")

            ag_layout = QHBoxLayout()
            txt_agreement = QLineEdit()
            txt_agreement.setReadOnly(True)
            btn_ag = QPushButton("Upload Agreement")
            btn_ag.setProperty("class", "btnSecondary")
            btn_ag.setStyleSheet("padding: 5px 10px; font-size: 12px;")
            btn_ag.clicked.connect(lambda _, n=c_num: self.browse_agreement(n))
            ag_layout.addWidget(txt_agreement)
            ag_layout.addWidget(btn_ag)

            f_layout.addRow("Interview Attended:", cmb_interview)
            f_layout.addRow("Interview Date:", dt_interview)
            f_layout.addRow("Company Name:", txt_company)
            f_layout.addRow("Interview Result:", txt_result)
            f_layout.addRow("Joined Company?:", cmb_joined)
            f_layout.addRow("Joined Date:", dt_joined)
            f_layout.addRow("Monthly Salary (₹):", txt_salary)
            f_layout.addRow("Designation / Position:", txt_pos)
            f_layout.addRow("Agreement Copy:", ag_layout)

            content_layout.addWidget(grp)
            self.company_widgets[c_num] = {
                "interview": cmb_interview,
                "interview_date": dt_interview,
                "company": txt_company,
                "result": txt_result,
                "joined": cmb_joined,
                "joined_date": dt_joined,
                "salary": txt_salary,
                "position": txt_pos,
                "agreement": txt_agreement
            }

        content_layout.addStretch()
        scroll.setWidget(scroll_content)
        outer_layout.addWidget(scroll)

    # ── Document Helpers (Multi-File Support) ─────────────────────────────────
    def _decode_file_list(self, raw_val) -> list:
        """Decode a doc_file_paths value to a clean list of path strings.
        Handles: list, semicolon string (legacy), JSON array string (new), plain path.
        """
        import json
        if isinstance(raw_val, (list, tuple)):
            return [str(p).strip() for p in raw_val if p and str(p).strip()]
        if not raw_val:
            return []
        s = str(raw_val).strip()
        if s.startswith("["):
            try:
                decoded = json.loads(s)
                if isinstance(decoded, list):
                    return [str(p).strip() for p in decoded if p and str(p).strip()]
            except Exception:
                pass
        return [p.strip() for p in s.split(";") if p.strip()]

    def upload_document_file(self, doc_type: str):
        """Uploads a new file under the given doc_type category without deleting previous files."""
        file_path, _ = QFileDialog.getOpenFileName(self, f"Select {doc_type} File", "", "All Files (*.*)")
        if file_path:
            if self.current_student_id:
                persisted = self.fm.save_document(file_path, self.current_student_id, doc_type)
            else:
                persisted = file_path

            curr_files = self._decode_file_list(self.doc_file_paths.get(doc_type, []))
            curr_files.append(persisted)
            self.doc_file_paths[doc_type] = curr_files

            if self.current_student_id:
                self.db.save_document_record(self.current_student_id, doc_type, curr_files)

            self.update_doc_table_view()

    def replace_document_file(self, doc_type: str, file_idx: int):
        """Replaces ONLY the file at index file_idx under doc_type. Other files remain untouched."""
        file_path, _ = QFileDialog.getOpenFileName(self, f"Select Replacement File for {doc_type}", "", "All Files (*.*)")
        if file_path:
            if self.current_student_id:
                persisted = self.fm.save_document(file_path, self.current_student_id, doc_type)
            else:
                persisted = file_path

            curr_files = self._decode_file_list(self.doc_file_paths.get(doc_type, []))
            if 0 <= file_idx < len(curr_files):
                curr_files[file_idx] = persisted
                self.doc_file_paths[doc_type] = curr_files
                if self.current_student_id:
                    self.db.save_document_record(self.current_student_id, doc_type, curr_files)
                self.update_doc_table_view()

    def remove_document_file(self, doc_type: str, file_idx: int):
        """Removes ONLY the file at index file_idx under doc_type. Other files remain untouched."""
        curr_files = self._decode_file_list(self.doc_file_paths.get(doc_type, []))
        if not (0 <= file_idx < len(curr_files)):
            return

        file_to_remove = curr_files[file_idx]
        file_name = os.path.basename(file_to_remove)

        confirm = QMessageBox.question(
            self, "Confirm Remove File",
            f"Remove '{file_name}' from '{doc_type}'?\n\nOther uploaded files will NOT be affected.",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if confirm == QMessageBox.Yes:
            curr_files.pop(file_idx)
            self.doc_file_paths[doc_type] = curr_files
            if curr_files:
                if self.current_student_id:
                    self.db.save_document_record(self.current_student_id, doc_type, curr_files)
            else:
                if doc_type in self.doc_file_paths:
                    del self.doc_file_paths[doc_type]
                if self.current_student_id:
                    self.db.delete_document_record(self.current_student_id, doc_type)
            self.update_doc_table_view()

    def open_specific_file(self, path: str):
        if path and os.path.exists(path):
            os.startfile(os.path.abspath(path))
        else:
            QMessageBox.warning(self, "File Missing", f"File could not be found:\n{path or 'Not Specified'}")

    def open_specific_folder(self, path: str):
        if path and os.path.exists(path):
            folder_path = os.path.dirname(os.path.abspath(path))
            os.startfile(folder_path)
        else:
            QMessageBox.warning(self, "Folder Missing", f"Folder could not be found for:\n{path or 'Not Specified'}")

    def update_doc_table_view(self):
        """Renders the Documents table with a compact, professional per-file row layout.
        Layout per document type row:
          Col 0: S.No
          Col 1: Document Type name + status badge
          Col 2: Compact file list widget — each file on its own line with
                 [Open] [Folder] [Replace] [Remove] and a [+ Upload File] button at bottom
        """
        from .widgets import create_svg_icon
        self.tbl_docs.setRowCount(0)

        BTN_SS_SM = "padding: 4px 9px; font-size: 12px; min-width: 52px;"
        BTN_SS_DANGER = "padding: 4px 9px; font-size: 12px; min-width: 58px;"
        FNAME_SS = "font-size: 12px; font-weight: 600; color: #2D3748; padding: 2px 4px;"
        MISSING_SS = "font-size: 12px; font-weight: 700; color: #C53030; padding: 2px 4px;"
        BADGE_OK = "background:#C6F6D5;color:#22543D;font-size:11px;font-weight:700;padding:3px 8px;border-radius:4px;"
        BADGE_MISS = "background:#FED7D7;color:#742A2A;font-size:11px;font-weight:700;padding:3px 8px;border-radius:4px;"
        BADGE_NONE = "background:#EDF2F7;color:#718096;font-size:11px;font-weight:600;padding:3px 8px;border-radius:4px;"

        for row, doc_type in enumerate(DOCUMENT_TYPES):
            self.tbl_docs.insertRow(row)
            file_list = self._decode_file_list(self.doc_file_paths.get(doc_type, []))

            # ── Col 0: S.No ──────────────────────────────────────────────────
            sno = QTableWidgetItem(str(row + 1))
            sno.setTextAlignment(Qt.AlignCenter)
            sno.setFlags(sno.flags() & ~Qt.ItemIsEditable)
            self.tbl_docs.setItem(row, 0, sno)

            # ── Col 1: Document Type + Status Badge ───────────────────────────
            col1_widget = QWidget()
            c1_layout = QVBoxLayout(col1_widget)
            c1_layout.setContentsMargins(6, 4, 4, 4)
            c1_layout.setSpacing(3)

            lbl_type = QLabel(doc_type)
            lbl_type.setStyleSheet("font-size: 12px; font-weight: 700; color: #1A365D;")
            lbl_type.setToolTip(doc_type)
            c1_layout.addWidget(lbl_type)

            lbl_badge = QLabel()
            if file_list:
                missing_count = sum(1 for f in file_list if not os.path.exists(f))
                if missing_count == 0:
                    badge_text = f"Uploaded ({len(file_list)} file{'s' if len(file_list) > 1 else ''})"
                    lbl_badge.setStyleSheet(BADGE_OK)
                else:
                    badge_text = f"{missing_count} file(s) missing"
                    lbl_badge.setStyleSheet(BADGE_MISS)
            else:
                badge_text = "Not Uploaded"
                lbl_badge.setStyleSheet(BADGE_NONE)
            lbl_badge.setText(badge_text)
            c1_layout.addWidget(lbl_badge)
            c1_layout.addStretch()
            self.tbl_docs.setCellWidget(row, 1, col1_widget)

            # ── Col 2: Compact File List + Upload Button ──────────────────────
            col2_widget = QWidget()
            c2_layout = QVBoxLayout(col2_widget)
            c2_layout.setContentsMargins(6, 4, 4, 4)
            c2_layout.setSpacing(3)

            for idx, f_path in enumerate(file_list):
                file_row_w = QWidget()
                fr = QHBoxLayout(file_row_w)
                fr.setContentsMargins(0, 0, 0, 0)
                fr.setSpacing(4)

                fname = os.path.basename(f_path)
                exists = os.path.exists(f_path)

                if exists:
                    lbl_f = QLabel(fname)
                    lbl_f.setStyleSheet(FNAME_SS)
                else:
                    lbl_f = QLabel(f"(Missing) {fname}")
                    lbl_f.setStyleSheet(MISSING_SS)
                lbl_f.setToolTip(f_path)
                fr.addWidget(lbl_f, 1)

                if exists:
                    btn_open = QPushButton("Open")
                    btn_open.setProperty("class", "btnSecondary")
                    btn_open.setStyleSheet(BTN_SS_SM)
                    btn_open.setToolTip(f"Open: {f_path}")
                    btn_open.clicked.connect(lambda _, p=f_path: self.open_specific_file(p))
                    fr.addWidget(btn_open)

                    btn_folder = QPushButton("Folder")
                    btn_folder.setProperty("class", "btnSecondary")
                    btn_folder.setStyleSheet(BTN_SS_SM)
                    btn_folder.setToolTip(f"Open folder of: {f_path}")
                    btn_folder.clicked.connect(lambda _, p=f_path: self.open_specific_folder(p))
                    fr.addWidget(btn_folder)

                btn_rep = QPushButton("Replace")
                btn_rep.setProperty("class", "btnSecondary")
                btn_rep.setStyleSheet(BTN_SS_SM)
                btn_rep.setToolTip(f"Replace only this file: {fname}")
                btn_rep.clicked.connect(lambda _, d=doc_type, i=idx: self.replace_document_file(d, i))
                fr.addWidget(btn_rep)

                btn_rem = QPushButton("Remove")
                btn_rem.setProperty("class", "btnDanger")
                btn_rem.setStyleSheet(BTN_SS_DANGER)
                btn_rem.setToolTip(f"Remove only this file: {fname}")
                btn_rem.clicked.connect(lambda _, d=doc_type, i=idx: self.remove_document_file(d, i))
                fr.addWidget(btn_rem)

                c2_layout.addWidget(file_row_w)

            # Always show + Upload File button
            btn_upload = QPushButton("+ Upload File")
            if not file_list:
                btn_upload.setProperty("class", "btnPrimary")
                btn_upload.setStyleSheet("padding: 3px 10px; font-size: 10.5px; min-width: 90px;")
            else:
                btn_upload.setProperty("class", "btnSecondary")
                btn_upload.setStyleSheet("padding: 2px 8px; font-size: 10px; min-width: 90px; color: #2B6CB0; font-weight:600;")
            btn_upload.setToolTip(f"Upload an additional file under {doc_type}")
            btn_upload.clicked.connect(lambda _, d=doc_type: self.upload_document_file(d))

            add_row = QHBoxLayout()
            add_row.setContentsMargins(0, 0, 0, 0)
            add_row.addWidget(btn_upload)
            add_row.addStretch()
            c2_layout.addLayout(add_row)
            c2_layout.addStretch()

            self.tbl_docs.setCellWidget(row, 2, col2_widget)

            # Row height: base 44px + 22px per extra file
            row_h = 58 + max(0, len(file_list) - 1) * 38
            self.tbl_docs.setRowHeight(row, row_h)

    def browse_cert_copy(self):
        path, _ = QFileDialog.getOpenFileName(self, "Upload Certificate Copy", "", "Files (*.pdf *.png *.jpg *.jpeg)")
        if path:
            self.txt_cert_file.setText(path)

    def browse_agreement(self, company_num: int):
        path, _ = QFileDialog.getOpenFileName(self, f"Upload Agreement Company {company_num}", "", "Files (*.pdf *.png *.jpg *.jpeg)")
        if path:
            self.company_widgets[company_num]["agreement"].setText(path)

    def recalculate_fee_balance(self):
        try:
            total = float(self.txt_total_fee.text() or 0)
        except ValueError:
            total = 0.0
        
        if self.current_student_id:
            paid = self.db.get_student_total_paid(self.current_student_id)
        else:
            paid = 0.0
            for r in range(self.tbl_payments.rowCount()):
                try:
                    paid += float(self.tbl_payments.item(r, 2).text().replace("₹", "").replace(",", "").strip())
                except Exception:
                    pass
        
        bal = total - paid
        self.lbl_paid_amount.setText(format_currency(paid))
        self.lbl_fee_balance.setText(format_currency(bal))

    def add_payment_clicked(self):
        amt_str = self.txt_pay_amount.text().strip()
        if not amt_str:
            QMessageBox.warning(self, "Input Required", "Please enter a valid payment amount.")
            return
        
        try:
            amt = float(amt_str)
        except ValueError:
            QMessageBox.warning(self, "Invalid Amount", "Please enter a numeric amount.")
            return

        date_str = self.dt_pay_date.get_date_str()
        mode = self.cmb_pay_mode.currentText()
        receipt = self.txt_receipt_no.text().strip()
        remarks = self.txt_pay_remarks.text().strip()

        if self.current_student_id:
            self.db.add_fee_payment(self.current_student_id, date_str, amt, mode, receipt, remarks)
            self.load_payment_history(self.current_student_id)
            self.saved_successfully.emit(self.current_student_id)
        else:
            r = self.tbl_payments.rowCount()
            self.tbl_payments.insertRow(r)
            month_name = self.dt_pay_date.date().toString("MMMM")
            self.tbl_payments.setItem(r, 0, QTableWidgetItem(date_str))
            self.tbl_payments.setItem(r, 1, QTableWidgetItem(month_name))
            self.tbl_payments.setItem(r, 2, QTableWidgetItem(format_currency(amt)))
            self.tbl_payments.setItem(r, 3, QTableWidgetItem(mode))
            self.tbl_payments.setItem(r, 4, QTableWidgetItem(receipt))
            self.tbl_payments.setItem(r, 5, QTableWidgetItem(remarks))

        self.txt_pay_amount.clear()
        self.txt_receipt_no.clear()
        self.txt_pay_remarks.clear()
        self.recalculate_fee_balance()

    def load_payment_history(self, student_id: str):
        payments = self.db.get_fee_payments(student_id)
        self.tbl_payments.setRowCount(0)
        for r, p in enumerate(payments):
            self.tbl_payments.insertRow(r)
            self.tbl_payments.setItem(r, 0, QTableWidgetItem(p.get("payment_date", "")))
            self.tbl_payments.setItem(r, 1, QTableWidgetItem(p.get("payment_month", "")))
            self.tbl_payments.setItem(r, 2, QTableWidgetItem(format_currency(float(p.get("amount", 0.0)))))
            self.tbl_payments.setItem(r, 3, QTableWidgetItem(p.get("payment_mode", "")))
            self.tbl_payments.setItem(r, 4, QTableWidgetItem(p.get("receipt_no", "")))
            self.tbl_payments.setItem(r, 5, QTableWidgetItem(p.get("remarks", "")))
        self.recalculate_fee_balance()

    def save_student_data(self):
        name = self.txt_name.text().strip()
        email = self.txt_email.text().strip()
        mobile = self.txt_mobile.text().strip()

        if email and "@" not in email:
            QMessageBox.warning(self, "Invalid Email", "Email must contain an '@' symbol if entered.")
            return

        data = {
            "student_id": self.current_student_id,
            "app_no": self.txt_app_no.text().strip(),
            "app_date": self.dt_app_date.get_date_str(),
            "batch_no": self.txt_batch_no.text().strip(),
            "name": name,
            "father_name": self.txt_father_name.text().strip(),
            "sex": self.cmb_sex.currentText(),
            "dob": self.dt_dob.get_date_str(),
            "mobile": mobile,
            "email": email,
            "education": self.txt_education.text().strip(),
            "course_preferred": self.cmb_course.currentText(),
            "branch_preferred": self.cmb_branch.currentText(),       # dropdown
            "batch_preferred": self.cmb_batch_pref.currentText(),    # dropdown
            "hostel_facility": self.cmb_hostel_fac.currentText(),
            "payment_preference": self.cmb_pay_pref.currentText(),   # dropdown
            "address": self.txt_address.toPlainText().strip(),
            "total_fee": self.txt_total_fee.text().strip(),
            "status": self.cmb_status.currentText(),
            "course_start_date": self.dt_course_start.get_date_str(),
            "course_end_date": self.dt_course_end.get_date_str(),
            "cert_issued": self.cmb_cert_issued.currentText(),
            "cert_date": self.dt_cert_date.get_date_str(),
            "cert_no": self.txt_cert_no.text().strip(),
        }

        if self.photo_widget.photo_path:
            temp_id = self.current_student_id or "NEW"
            data["photo_path"] = self.fm.save_photo(self.photo_widget.photo_path, temp_id)

        if self.txt_cert_file.text().strip():
            temp_id = self.current_student_id or "NEW"
            data["cert_copy_path"] = self.fm.save_certificate_copy(self.txt_cert_file.text().strip(), temp_id)

        student_id = self.db.save_or_update_student(data)
        self.current_student_id = student_id
        self.lbl_student_id.setText(f"({student_id})")

        # Record any pending payment in the entry box
        amt_str = self.txt_pay_amount.text().strip()
        if amt_str:
            try:
                amt = float(amt_str)
                if amt > 0:
                    self.db.add_fee_payment(
                        student_id,
                        self.dt_pay_date.get_date_str(),
                        amt,
                        self.cmb_pay_mode.currentText(),
                        self.txt_receipt_no.text().strip(),
                        self.txt_pay_remarks.text().strip()
                    )
                    self.txt_pay_amount.clear()
                    self.txt_receipt_no.clear()
                    self.txt_pay_remarks.clear()
            except ValueError:
                pass

        self.load_payment_history(student_id)

        # Save Placement records (Company 1, 2, 3)
        for c_num, widgets in self.company_widgets.items():
            agree_path = widgets["agreement"].text().strip()
            if agree_path:
                agree_path = self.fm.save_agreement_copy(agree_path, student_id, c_num)

            p_data = {
                "interview_attended": widgets["interview"].currentText(),
                "interview_date": widgets["interview_date"].get_date_str(),
                "company_name": widgets["company"].text().strip(),
                "interview_result": widgets["result"].text().strip(),
                "joined": widgets["joined"].currentText(),
                "joined_date": widgets["joined_date"].get_date_str(),
                "salary": widgets["salary"].text().strip(),
                "position": widgets["position"].text().strip(),
                "agreement_path": agree_path
            }
            self.db.save_placement_record(student_id, c_num, p_data)

        # Save Hostel & Review
        self.db.save_hostel_record(student_id, {
            "hostel_required": self.cmb_hostel_req.currentText(),
            "joining_date": self.dt_hostel_join.get_date_str(),
            "hostel_fee": self.txt_hostel_fee.text().strip(),
            "hostel_paid": self.txt_hostel_paid.text().strip(),
            "last_payment_date": self.dt_hostel_last_pay.get_date_str(),
            "remarks": self.txt_hostel_remarks.toPlainText().strip()
        })

        self.db.save_course_review(student_id, {
            "review_posted": self.cmb_review_posted.currentText(),
            "review_date": self.dt_review_date.get_date_str(),
            "platform": self.cmb_platform.currentText(),
            "review_link": self.txt_review_link.text().strip(),
            "remarks": self.txt_review_remarks.toPlainText().strip()
        })

        for doc_type, raw_val in list(self.doc_file_paths.items()):
            file_list = self._decode_file_list(raw_val)

            new_file_list = []
            for src_path in file_list:
                if src_path and os.path.exists(src_path):
                    persisted_doc = self.fm.save_document(src_path, student_id, doc_type)
                    new_file_list.append(persisted_doc)
                elif src_path:
                    new_file_list.append(src_path)

            self.doc_file_paths[doc_type] = new_file_list
            if new_file_list:
                self.db.save_document_record(student_id, doc_type, new_file_list)

        self.update_doc_table_view()

        QMessageBox.information(self, "Success", f"Student Record [{student_id}] saved successfully.")
        self.saved_successfully.emit(student_id)

    def load_student_data(self, student_id: str):
        student = self.db.get_student_by_id(student_id)
        if not student:
            return

        self.current_student_id = student_id
        self.lbl_title.setText("Edit Student Record")
        self.lbl_student_id.setText(f"({student_id})")

        self.txt_app_no.setText(student.get("app_no", ""))
        self.dt_app_date.set_date_str(student.get("app_date", ""))
        self.txt_batch_no.setText(student.get("batch_no", ""))
        self.txt_name.setText(student.get("name", ""))
        self.txt_father_name.setText(student.get("father_name", ""))
        self.cmb_sex.setCurrentText(student.get("sex", "Male"))
        self.dt_dob.set_date_str(student.get("dob", ""))
        self.txt_mobile.setText(student.get("mobile", ""))
        self.txt_email.setText(student.get("email", ""))
        self.txt_education.setText(student.get("education", ""))
        self.cmb_course.setCurrentText(student.get("course_preferred", "Normal"))

        # Load dropdown values — safely handles old free-text data
        _set_combo_text(self.cmb_branch, student.get("branch_preferred", ""))
        _set_combo_text(self.cmb_batch_pref, student.get("batch_preferred", ""))
        _set_combo_text(self.cmb_pay_pref, student.get("payment_preference", ""))

        self.cmb_hostel_fac.setCurrentText(student.get("hostel_facility", "No"))
        self.txt_address.setPlainText(student.get("address", ""))
        self.photo_widget.set_photo_path(student.get("photo_path", ""))

        self.txt_total_fee.setText(str(student.get("total_fee", 0.0)))
        self.load_payment_history(student_id)

        self.dt_course_start.set_date_str(student.get("course_start_date", ""))
        self.dt_course_end.set_date_str(student.get("course_end_date", ""))
        self.cmb_status.setCurrentText(student.get("status", "Active"))
        self.cmb_cert_issued.setCurrentText(student.get("cert_issued", "No"))
        self.dt_cert_date.set_date_str(student.get("cert_date", ""))
        self.txt_cert_no.setText(student.get("cert_no", ""))
        self.txt_cert_file.setText(student.get("cert_copy_path", ""))

        placements = self.db.get_placements(student_id)
        for c_num in [1, 2, 3]:
            rec = placements.get(c_num, {})
            w = self.company_widgets[c_num]
            w["interview"].setCurrentText(rec.get("interview_attended", "No"))
            w["interview_date"].set_date_str(rec.get("interview_date", ""))
            w["company"].setText(rec.get("company_name", ""))
            w["result"].setText(rec.get("interview_result", ""))
            w["joined"].setCurrentText(rec.get("joined", "No"))
            w["joined_date"].set_date_str(rec.get("joined_date", ""))
            w["salary"].setText(rec.get("salary", ""))
            w["position"].setText(rec.get("position", ""))
            w["agreement"].setText(rec.get("agreement_path", ""))

        hostel = self.db.get_hostel_record(student_id)
        self.cmb_hostel_req.setCurrentText(hostel.get("hostel_required", "No"))
        self.dt_hostel_join.set_date_str(hostel.get("joining_date", ""))
        self.txt_hostel_fee.setText(str(hostel.get("hostel_fee", 0.0)))
        self.txt_hostel_paid.setText(str(hostel.get("hostel_paid", 0.0)))
        self.dt_hostel_last_pay.set_date_str(hostel.get("last_payment_date", ""))
        self.txt_hostel_remarks.setPlainText(hostel.get("remarks", ""))

        review = self.db.get_course_review(student_id)
        self.cmb_review_posted.setCurrentText(review.get("review_posted", "No"))
        self.dt_review_date.set_date_str(review.get("review_date", ""))
        self.cmb_platform.setCurrentText(review.get("platform", "Google"))
        self.txt_review_link.setText(review.get("review_link", ""))
        self.txt_review_remarks.setPlainText(review.get("remarks", ""))

        self.doc_file_paths = self.db.get_student_documents(student_id)
        self.update_doc_table_view()

    def clear_form(self):
        self.current_student_id = None
        self.lbl_title.setText("Register New Student")
        self.lbl_student_id.setText("")

        self.txt_app_no.clear()
        self.dt_app_date.setDate(QDate.currentDate())
        self.txt_batch_no.clear()
        self.txt_name.clear()
        self.txt_father_name.clear()
        self.cmb_sex.setCurrentIndex(0)
        self.dt_dob.setDate(QDate.currentDate())
        self.txt_mobile.clear()
        self.txt_email.clear()
        self.txt_education.clear()
        self.cmb_course.setCurrentIndex(0)
        self.cmb_branch.setCurrentIndex(0)
        self.cmb_batch_pref.setCurrentIndex(0)
        self.cmb_hostel_fac.setCurrentIndex(0)
        self.cmb_pay_pref.setCurrentIndex(0)
        self.txt_address.clear()
        self.photo_widget.clear_photo()

        self.txt_total_fee.setText("0")
        self.txt_pay_amount.clear()
        self.txt_receipt_no.clear()
        self.txt_pay_remarks.clear()
        self.tbl_payments.setRowCount(0)
        self.recalculate_fee_balance()

        self.dt_course_start.setDate(QDate.currentDate())
        self.dt_course_end.setDate(QDate.currentDate())
        self.cmb_status.setCurrentIndex(0)
        self.cmb_cert_issued.setCurrentIndex(0)
        self.dt_cert_date.setDate(QDate.currentDate())
        self.txt_cert_no.clear()
        self.txt_cert_file.clear()

        for c_num in [1, 2, 3]:
            w = self.company_widgets[c_num]
            w["interview"].setCurrentIndex(0)
            w["interview_date"].setDate(QDate.currentDate())
            w["company"].clear()
            w["result"].clear()
            w["joined"].setCurrentIndex(0)
            w["joined_date"].setDate(QDate.currentDate())
            w["salary"].clear()
            w["position"].clear()
            w["agreement"].clear()

        self.cmb_hostel_req.setCurrentIndex(0)
        self.dt_hostel_join.setDate(QDate.currentDate())
        self.txt_hostel_fee.setText("0")
        self.txt_hostel_paid.setText("0")
        self.dt_hostel_last_pay.setDate(QDate.currentDate())
        self.txt_hostel_remarks.clear()

        self.cmb_review_posted.setCurrentIndex(0)
        self.dt_review_date.setDate(QDate.currentDate())
        self.cmb_platform.setCurrentIndex(0)
        self.txt_review_link.clear()
        self.txt_review_remarks.clear()

        self.doc_file_paths = {}
        self.update_doc_table_view()

    def generate_pdf(self):
        if not self.current_student_id:
            QMessageBox.warning(self, "Save Required", "Please save the student before generating a PDF.")
            return
        
        try:
            pdf_path = self.pdf_gen.generate_student_master_record(self.current_student_id)
            QMessageBox.information(self, "PDF Generated", f"PDF Master Record saved to:\n{pdf_path}")
            os.startfile(pdf_path)
        except Exception as e:
            QMessageBox.critical(self, "PDF Error", f"Failed to generate PDF: {e}")

    def print_record(self):
        if not self.current_student_id:
            QMessageBox.warning(self, "Save Required", "Please save the student before printing.")
            return
        
        try:
            pdf_path = self.pdf_gen.generate_student_master_record(self.current_student_id)
            success, msg = print_pdf_file(pdf_path, self)
            if success:
                QMessageBox.information(self, "Print Record", msg)
            else:
                QMessageBox.warning(self, "Print Record", msg)
        except Exception as e:
            QMessageBox.critical(self, "Printer Error", f"Failed to generate or print record:\n{e}")
