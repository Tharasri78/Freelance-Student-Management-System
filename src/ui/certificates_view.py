import os
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget, QTableWidgetItem,
    QHeaderView, QPushButton, QMessageBox, QFileDialog, QSizePolicy
)
from PySide6.QtCore import Qt

class CertificatesView(QWidget):
    def __init__(self, db_manager, file_manager, parent=None):
        super().__init__(parent)
        self.db = db_manager
        self.fm = file_manager
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 22, 24, 24)
        main_layout.setSpacing(16)

        lbl_title = QLabel("Certificates Management")
        lbl_title.setStyleSheet("font-size: 22px; font-weight: 700; color: #1A365D;")
        main_layout.addWidget(lbl_title)

        self.tbl_certs = QTableWidget(0, 7)
        self.tbl_certs.setHorizontalHeaderLabels([
            "STUDENT ID", "STUDENT NAME", "COURSE", "ISSUED STATUS", "ISSUE DATE", "CERTIFICATE NO.", "CERTIFICATE COPY"
        ])
        
        h_header = self.tbl_certs.horizontalHeader()
        h_header.setMinimumSectionSize(90)
        h_header.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        h_header.setSectionResizeMode(1, QHeaderView.Stretch)
        h_header.setSectionResizeMode(2, QHeaderView.Interactive)
        h_header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        h_header.setSectionResizeMode(4, QHeaderView.ResizeToContents)
        h_header.setSectionResizeMode(5, QHeaderView.ResizeToContents)
        h_header.setSectionResizeMode(6, QHeaderView.Stretch)

        self.tbl_certs.setColumnWidth(1, 180)
        self.tbl_certs.setColumnWidth(2, 150)
        self.tbl_certs.setColumnWidth(5, 140)
        self.tbl_certs.setColumnWidth(6, 560)
        self.tbl_certs.verticalHeader().setVisible(True)
        self.tbl_certs.verticalHeader().setDefaultSectionSize(52)
        self.tbl_certs.setAlternatingRowColors(True)
        self.tbl_certs.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)

        main_layout.addWidget(self.tbl_certs, 1)
        self.load_certificates()

    def upload_cert_file(self, student_id: str):
        file_path, _ = QFileDialog.getOpenFileName(self, "Upload Certificate Copy", "", "Files (*.pdf *.png *.jpg *.jpeg)")
        if file_path:
            persisted = self.fm.save_certificate_copy(file_path, student_id)
            file_list = self.db.get_student_certificate_files(student_id)
            file_list.append(persisted)
            self.db.save_student_certificate_files(student_id, file_list)
            self.load_certificates()

    def replace_cert_file(self, student_id: str, file_idx: int):
        file_path, _ = QFileDialog.getOpenFileName(self, "Select Replacement Certificate Copy", "", "Files (*.pdf *.png *.jpg *.jpeg)")
        if file_path:
            persisted = self.fm.save_certificate_copy(file_path, student_id)
            file_list = self.db.get_student_certificate_files(student_id)
            if 0 <= file_idx < len(file_list):
                file_list[file_idx] = persisted
                self.db.save_student_certificate_files(student_id, file_list)
                self.load_certificates()

    def remove_cert_file(self, student_id: str, file_idx: int):
        file_list = self.db.get_student_certificate_files(student_id)
        if not (0 <= file_idx < len(file_list)):
            return
        fname = os.path.basename(file_list[file_idx])
        confirm = QMessageBox.question(
            self, "Confirm Remove Certificate",
            f"Are you sure you want to remove '{fname}'?",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if confirm == QMessageBox.Yes:
            file_list.pop(file_idx)
            self.db.save_student_certificate_files(student_id, file_list)
            self.load_certificates()

    def open_file(self, path: str):
        if path and os.path.exists(path):
            os.startfile(os.path.abspath(path))
        else:
            QMessageBox.warning(self, "File Missing", f"File could not be found:\n{path}")

    def open_folder(self, path: str):
        if path and os.path.exists(path):
            folder_path = os.path.dirname(os.path.abspath(path))
            os.startfile(folder_path)
        else:
            QMessageBox.warning(self, "Folder Missing", f"Folder could not be found for:\n{path}")

    def load_certificates(self):
        from .widgets import create_svg_icon
        students = self.db.get_all_students()
        self.tbl_certs.setRowCount(0)
        
        for row, st in enumerate(students):
            st_id = st["student_id"]
            self.tbl_certs.insertRow(row)
            
            # 0. Student ID
            self.tbl_certs.setItem(row, 0, QTableWidgetItem(st_id))
            
            # 1. Student Name
            item_name = QTableWidgetItem(st.get("name", ""))
            item_name.setToolTip(st.get("name", ""))
            self.tbl_certs.setItem(row, 1, item_name)
            
            # 2. Course
            self.tbl_certs.setItem(row, 2, QTableWidgetItem(st.get("course_preferred", "")))
            
            # 3. Issued Status
            self.tbl_certs.setItem(row, 3, QTableWidgetItem(st.get("cert_issued", "No")))
            
            # 4. Issue Date
            self.tbl_certs.setItem(row, 4, QTableWidgetItem(st.get("cert_date", "")))
            
            # 5. Certificate No.
            self.tbl_certs.setItem(row, 5, QTableWidgetItem(st.get("cert_no", "")))

            # 6. Certificate Copies & Actions
            file_list = self.db.get_student_certificate_files(st_id)
            
            files_container = QWidget()
            fc_layout = QVBoxLayout(files_container)
            fc_layout.setContentsMargins(8, 6, 8, 6)
            fc_layout.setSpacing(6)

            for idx, f_path in enumerate(file_list):
                file_row = QWidget()
                fr_layout = QHBoxLayout(file_row)
                fr_layout.setContentsMargins(0, 0, 0, 0)
                fr_layout.setSpacing(8)

                fname = os.path.basename(f_path)
                lbl_fname = QLabel(fname)
                lbl_fname.setStyleSheet("font-size: 12px; font-weight: 600; color: #2D3748;")
                lbl_fname.setToolTip(f_path)
                fr_layout.addWidget(lbl_fname, 1)

                if os.path.exists(f_path):
                    btn_open = QPushButton("Open")
                    btn_open.setIcon(create_svg_icon("open", "#2D3748", 13))
                    btn_open.setProperty("class", "btnSecondary")
                    btn_open.setStyleSheet("padding: 4px 9px; font-size: 12px; min-width: 48px;")
                    btn_open.clicked.connect(lambda _, p=f_path: self.open_file(p))

                    btn_folder = QPushButton("Folder")
                    btn_folder.setIcon(create_svg_icon("folder", "#2D3748", 13))
                    btn_folder.setProperty("class", "btnSecondary")
                    btn_folder.setStyleSheet("padding: 4px 9px; font-size: 12px; min-width: 58px;")
                    btn_folder.clicked.connect(lambda _, p=f_path: self.open_folder(p))

                    fr_layout.addWidget(btn_open)
                    fr_layout.addWidget(btn_folder)
                else:
                    lbl_err = QLabel("(Missing)")
                    lbl_err.setStyleSheet("color: #C53030; font-size: 12px; font-weight: 700;")
                    fr_layout.addWidget(lbl_err)

                btn_replace = QPushButton("Replace")
                btn_replace.setIcon(create_svg_icon("replace", "#2D3748", 13))
                btn_replace.setProperty("class", "btnSecondary")
                btn_replace.setStyleSheet("padding: 4px 9px; font-size: 12px; min-width: 64px;")
                btn_replace.clicked.connect(lambda _, s=st_id, i=idx: self.replace_cert_file(s, i))

                btn_remove = QPushButton("Remove")
                btn_remove.setIcon(create_svg_icon("delete", "#FFFFFF", 13))
                btn_remove.setProperty("class", "btnDanger")
                btn_remove.setStyleSheet("padding: 4px 9px; font-size: 12px; min-width: 62px;")
                btn_remove.clicked.connect(lambda _, s=st_id, i=idx: self.remove_cert_file(s, i))

                fr_layout.addWidget(btn_replace)
                fr_layout.addWidget(btn_remove)
                fc_layout.addWidget(file_row)

            btn_add = QPushButton("+ Upload Certificate" if file_list else "+ Upload Certificate")
            btn_add.setIcon(create_svg_icon("add", "#FFFFFF" if not file_list else "#2D3748", 13))
            if not file_list:
                btn_add.setProperty("class", "btnPrimary")
                btn_add.setStyleSheet("padding: 5px 12px; font-size: 12px; min-width: 132px;")
            else:
                btn_add.setProperty("class", "btnSecondary")
                btn_add.setStyleSheet("padding: 5px 12px; font-size: 12px; min-width: 132px; font-weight: 600; color: #2B6CB0;")
            
            btn_add.clicked.connect(lambda _, s=st_id: self.upload_cert_file(s))
            
            add_row = QHBoxLayout()
            add_row.setContentsMargins(0, 0, 0, 0)
            add_row.addWidget(btn_add)
            add_row.addStretch()
            fc_layout.addLayout(add_row)

            self.tbl_certs.setCellWidget(row, 6, files_container)
            
            calculated_row_h = max(58, (len(file_list) * 38) + 42)
            self.tbl_certs.setRowHeight(row, calculated_row_h)
