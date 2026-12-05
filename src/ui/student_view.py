from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox
)
from PySide6.QtCore import Qt, Signal

from ..utils.pdf_generator import format_currency, PDFGenerator
from ..utils.printer import print_pdf_file

class StudentListView(QWidget):
    request_edit_student = Signal(str)
    request_new_student = Signal()
    student_deleted = Signal(str)

    def __init__(self, db_manager, file_manager, parent=None):
        super().__init__(parent)
        self.db = db_manager
        self.fm = file_manager
        self.pdf_gen = PDFGenerator(self.fm, self.db)
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 22, 24, 24)
        main_layout.setSpacing(16)

        # Header Bar
        top_layout = QHBoxLayout()
        lbl_title = QLabel("Student Directory & Records")
        lbl_title.setStyleSheet("font-size: 22px; font-weight: 700; color: #1A365D;")
        
        btn_register = QPushButton("+ Register New Student")
        btn_register.setProperty("class", "btnPrimary")
        btn_register.setStyleSheet("font-size: 13px; font-weight: 700; padding: 6px 16px;")
        btn_register.clicked.connect(self.request_new_student.emit)

        top_layout.addWidget(lbl_title)
        top_layout.addStretch()
        top_layout.addWidget(btn_register)

        main_layout.addLayout(top_layout)

        # Search Bar
        search_layout = QHBoxLayout()
        self.txt_search = QLineEdit()
        self.txt_search.setPlaceholderText("Search by Student ID, Name, Mobile, App No, Batch, Course, Company, or Status...")
        self.txt_search.textChanged.connect(self.search_students)

        btn_clear = QPushButton("Clear Search")
        btn_clear.setProperty("class", "btnSecondary")
        btn_clear.clicked.connect(self.clear_search)

        search_layout.addWidget(self.txt_search, 1)
        search_layout.addWidget(btn_clear)

        main_layout.addLayout(search_layout)

        # Table Columns: # | Student ID | Student Name | Mobile | Course | Admission Date | Total Fees | Paid | Balance Fees | Actions
        self.tbl_students = QTableWidget(0, 10)
        self.tbl_students.setHorizontalHeaderLabels([
            "#", "Student ID", "Student Name", "Mobile", "Course", "Admission Date", "Total Fees", "Paid", "Balance Fees", "Actions"
        ])
        
        h_header = self.tbl_students.horizontalHeader()
        h_header.setMinimumSectionSize(50)
        h_header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        h_header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        h_header.setSectionResizeMode(2, QHeaderView.Stretch)
        h_header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        h_header.setSectionResizeMode(4, QHeaderView.Interactive)
        h_header.setSectionResizeMode(5, QHeaderView.ResizeToContents)
        h_header.setSectionResizeMode(6, QHeaderView.ResizeToContents)
        h_header.setSectionResizeMode(7, QHeaderView.ResizeToContents)
        h_header.setSectionResizeMode(8, QHeaderView.ResizeToContents)
        h_header.setSectionResizeMode(9, QHeaderView.ResizeToContents)
        
        self.tbl_students.setColumnWidth(2, 220)
        self.tbl_students.setColumnWidth(4, 180)
        self.tbl_students.setColumnWidth(9, 270)
        self.tbl_students.verticalHeader().setVisible(True)
        self.tbl_students.verticalHeader().setDefaultSectionSize(44)
        self.tbl_students.setAlternatingRowColors(True)
        self.tbl_students.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)

        self.tbl_students.cellDoubleClicked.connect(self.on_cell_double_clicked)
        main_layout.addWidget(self.tbl_students, 1)

        self.load_students()

    def search_students(self):
        query = self.txt_search.text()
        self.load_students(query)

    def clear_search(self):
        self.txt_search.clear()
        self.load_students()

    def load_students(self, query: str = ""):
        students = self.db.get_all_students(query)
        self.tbl_students.setRowCount(0)

        for row, st in enumerate(students):
            self.tbl_students.insertRow(row)
            st_id = st["student_id"]
            st_name = st.get("name", "")

            # 0. S.No
            item_sno = QTableWidgetItem(str(row + 1))
            item_sno.setTextAlignment(Qt.AlignCenter)
            self.tbl_students.setItem(row, 0, item_sno)

            # 1. Student ID
            self.tbl_students.setItem(row, 1, QTableWidgetItem(st_id))

            # 2. Student Name (Full name visible without truncation)
            item_name = QTableWidgetItem(st_name)
            item_name.setToolTip(st_name)
            self.tbl_students.setItem(row, 2, item_name)

            # 3. Mobile
            self.tbl_students.setItem(row, 3, QTableWidgetItem(st.get("mobile", "")))

            # 4. Course
            self.tbl_students.setItem(row, 4, QTableWidgetItem(st.get("course_preferred", "")))

            # 5. Admission Date
            self.tbl_students.setItem(row, 5, QTableWidgetItem(st.get("app_date", st.get("created_at", "")[:10])))

            # 6. Total Fees
            self.tbl_students.setItem(row, 6, QTableWidgetItem(format_currency(st.get("total_fee", 0.0))))

            # 7. Paid
            self.tbl_students.setItem(row, 7, QTableWidgetItem(format_currency(st.get("paid_amount", 0.0))))

            # 8. Balance Fees
            self.tbl_students.setItem(row, 8, QTableWidgetItem(format_currency(st.get("balance_amount", 0.0))))

            # 9. Actions
            btn_box = QWidget()
            b_layout = QHBoxLayout(btn_box)
            b_layout.setContentsMargins(6, 4, 6, 4)
            b_layout.setSpacing(6)

            btn_edit = QPushButton("View")
            btn_edit.setProperty("class", "btnPrimary")
            btn_edit.setStyleSheet("padding: 4px 10px; font-size: 12px; min-width: 44px;")
            btn_edit.clicked.connect(lambda _, s=st_id: self.request_edit_student.emit(s))

            btn_pdf = QPushButton("PDF")
            btn_pdf.setProperty("class", "btnSecondary")
            btn_pdf.setStyleSheet("padding: 4px 9px; font-size: 12px; min-width: 40px;")
            btn_pdf.clicked.connect(lambda _, s=st_id: self.generate_pdf(s))

            btn_print = QPushButton("Print")
            btn_print.setProperty("class", "btnSecondary")
            btn_print.setStyleSheet("padding: 4px 9px; font-size: 12px; min-width: 48px;")
            btn_print.clicked.connect(lambda _, s=st_id: self.print_record(s))

            btn_delete = QPushButton("Delete")
            btn_delete.setProperty("class", "btnDanger")
            btn_delete.setStyleSheet("padding: 4px 9px; font-size: 12px; min-width: 52px;")
            btn_delete.clicked.connect(lambda _, s=st_id, n=st_name: self.confirm_delete_student(s, n))

            b_layout.addWidget(btn_edit)
            b_layout.addWidget(btn_pdf)
            b_layout.addWidget(btn_print)
            b_layout.addWidget(btn_delete)

            self.tbl_students.setCellWidget(row, 9, btn_box)

    def confirm_delete_student(self, student_id: str, student_name: str):
        msg_box = QMessageBox(self)
        msg_box.setIcon(QMessageBox.Warning)
        msg_box.setWindowTitle("Confirm Permanent Deletion")
        msg_box.setText(f"Are you sure you want to permanently delete student [{student_id}] - {student_name} and all associated records?")
        msg_box.setInformativeText("This will delete the student database record, payment history, photos, uploaded certificates, agreements, and document files. This action cannot be undone.")
        
        btn_cancel = msg_box.addButton("Cancel", QMessageBox.RejectRole)
        btn_del = msg_box.addButton("Delete", QMessageBox.AcceptRole)
        msg_box.setDefaultButton(btn_cancel)

        msg_box.exec()

        if msg_box.clickedButton() == btn_del:
            success = self.db.delete_student_cascade(student_id, self.fm)
            if success:
                QMessageBox.information(self, "Deleted", f"Student record [{student_id}] deleted successfully.")
                self.load_students()
                self.student_deleted.emit(student_id)
            else:
                QMessageBox.critical(self, "Error", f"Failed to delete student [{student_id}].")

    def on_cell_double_clicked(self, row: int, col: int):
        item = self.tbl_students.item(row, 1)
        if item:
            self.request_edit_student.emit(item.text())

    def generate_pdf(self, student_id: str):
        try:
            pdf_path = self.pdf_gen.generate_student_master_record(student_id)
            QMessageBox.information(self, "PDF Generated", f"PDF saved to:\n{pdf_path}")
            import os
            os.startfile(pdf_path)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to generate PDF: {e}")

    def print_record(self, student_id: str):
        try:
            pdf_path = self.pdf_gen.generate_student_master_record(student_id)
            success, msg = print_pdf_file(pdf_path, self)
            if success:
                QMessageBox.information(self, "Print Record", msg)
            else:
                QMessageBox.warning(self, "Print Record", msg)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to generate or print record:\n{e}")
