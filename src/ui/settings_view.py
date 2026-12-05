from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QGroupBox, QFormLayout, QLineEdit, QPushButton
)
import os

from ..utils.file_manager import (
    INSTITUTE_NAME, INSTITUTE_ADDRESS, INSTITUTE_PHONE,
    INSTITUTE_EMAIL, INSTITUTE_WEBSITE, INSTITUTE_TAGLINE
)

class SettingsView(QWidget):
    def __init__(self, db_manager, file_manager, parent=None):
        super().__init__(parent)
        self.db = db_manager
        self.fm = file_manager
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(16)

        lbl_title = QLabel("System Settings & Configuration")
        lbl_title.setStyleSheet("font-size: 20px; font-weight: bold; color: #1A365D;")
        main_layout.addWidget(lbl_title)

        # Institute Info Group
        grp_inst = QGroupBox("Institute Information")
        i_layout = QFormLayout(grp_inst)

        self.txt_inst_name = QLineEdit(INSTITUTE_NAME)
        self.txt_inst_name.setReadOnly(True)

        self.txt_inst_addr = QLineEdit(INSTITUTE_ADDRESS)
        self.txt_inst_addr.setReadOnly(True)

        self.txt_inst_phone = QLineEdit(INSTITUTE_PHONE)
        self.txt_inst_phone.setReadOnly(True)

        self.txt_inst_email = QLineEdit(INSTITUTE_EMAIL)
        self.txt_inst_email.setReadOnly(True)

        self.txt_inst_web = QLineEdit(INSTITUTE_WEBSITE)
        self.txt_inst_web.setReadOnly(True)

        i_layout.addRow("Institute Name:", self.txt_inst_name)
        i_layout.addRow("Address:", self.txt_inst_addr)
        i_layout.addRow("Phone Numbers:", self.txt_inst_phone)
        i_layout.addRow("Email:", self.txt_inst_email)
        i_layout.addRow("Website:", self.txt_inst_web)

        main_layout.addWidget(grp_inst)

        # Storage Location Group
        grp_storage = QGroupBox("Data Storage & Persistence Settings")
        s_layout = QFormLayout(grp_storage)

        self.txt_data_dir = QLineEdit(str(self.fm.base_dir))
        self.txt_data_dir.setReadOnly(True)

        self.txt_db_path = QLineEdit(str(self.fm.db_path))
        self.txt_db_path.setReadOnly(True)

        btn_open_folder = QPushButton("Open Data Folder in Explorer")
        btn_open_folder.setProperty("class", "btnSecondary")
        btn_open_folder.clicked.connect(lambda: os.startfile(str(self.fm.base_dir)))

        s_layout.addRow("StudentData Directory:", self.txt_data_dir)
        s_layout.addRow("SQLite Database Location:", self.txt_db_path)
        s_layout.addRow("Explorer Actions:", btn_open_folder)

        main_layout.addWidget(grp_storage)
        main_layout.addStretch()
