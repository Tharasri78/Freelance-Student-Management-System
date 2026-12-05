import os
import shutil
import zipfile
import datetime
from pathlib import Path
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QFileDialog,
    QTableWidget, QTableWidgetItem, QHeaderView, QGroupBox, QMessageBox, QFrame
)
from PySide6.QtCore import Qt

from .widgets import create_svg_icon

class BackupView(QWidget):
    def __init__(self, db_manager, file_manager, parent=None):
        super().__init__(parent)
        self.db = db_manager
        self.fm = file_manager
        self.init_ui()

    def init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(18, 18, 18, 18)
        main_layout.setSpacing(14)

        # Header Section
        lbl_title = QLabel("BACKUP & RESTORE")
        lbl_title.setStyleSheet("font-size: 18px; font-weight: 800; color: #1A365D;")
        
        lbl_sub = QLabel("Protect your complete Student Management System data.")
        lbl_sub.setStyleSheet("font-size: 12px; color: #718096; font-weight: 600;")

        header_box = QVBoxLayout()
        header_box.setSpacing(2)
        header_box.addWidget(lbl_title)
        header_box.addWidget(lbl_sub)
        main_layout.addLayout(header_box)

        # Top 2 Cards: CREATE BACKUP & RESTORE BACKUP
        top_cards_layout = QHBoxLayout()
        top_cards_layout.setSpacing(14)

        # ── CARD 1: CREATE BACKUP ─────────────────────────────────────────────
        grp_create = QGroupBox("CREATE BACKUP")
        grp_create.setStyleSheet("QGroupBox { background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 8px; font-weight: 700; color: #1A365D; margin-top: 6px; padding-top: 14px; }")
        c_layout = QVBoxLayout(grp_create)
        c_layout.setContentsMargins(16, 16, 16, 16)
        c_layout.setSpacing(10)

        lbl_c_desc = QLabel(
            "Create a complete compressed backup containing:\n"
            "• SQLite Database\n"
            "• Student Photos\n"
            "• Student Documents\n"
            "• Course Certificates\n"
            "• Placement Agreements"
        )
        lbl_c_desc.setStyleSheet("color: #4A5568; font-size: 12px; line-height: 1.4;")
        lbl_c_desc.setWordWrap(True)

        btn_create = QPushButton("  CREATE FULL BACKUP")
        btn_create.setIcon(create_svg_icon("backup", "#FFFFFF", 18))
        btn_create.setProperty("class", "btnPrimary")
        btn_create.setStyleSheet("font-size: 13px; font-weight: 700; padding: 10px 18px;")
        btn_create.clicked.connect(self.create_backup)

        c_layout.addWidget(lbl_c_desc)
        c_layout.addStretch()
        c_layout.addWidget(btn_create)

        top_cards_layout.addWidget(grp_create, 1)

        # ── CARD 2: RESTORE BACKUP ────────────────────────────────────────────
        grp_restore = QGroupBox("RESTORE BACKUP")
        grp_restore.setStyleSheet("QGroupBox { background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 8px; font-weight: 700; color: #1A365D; margin-top: 6px; padding-top: 14px; }")
        r_layout = QVBoxLayout(grp_restore)
        r_layout.setContentsMargins(16, 16, 16, 16)
        r_layout.setSpacing(10)

        lbl_r_desc = QLabel(
            "Restore a previous complete StudentData backup ZIP archive.\n\n"
            "Safety Guarantee: An automatic safety backup will be created "
            "immediately before performing any restore operation."
        )
        lbl_r_desc.setStyleSheet("color: #4A5568; font-size: 12px; line-height: 1.4;")
        lbl_r_desc.setWordWrap(True)

        btn_restore = QPushButton("  RESTORE FROM BACKUP")
        btn_restore.setIcon(create_svg_icon("open", "#2D3748", 18))
        btn_restore.setProperty("class", "btnSecondary")
        btn_restore.setStyleSheet("font-size: 13px; font-weight: 700; padding: 10px 18px;")
        btn_restore.clicked.connect(self.restore_backup)

        r_layout.addWidget(lbl_r_desc)
        r_layout.addStretch()
        r_layout.addWidget(btn_restore)

        top_cards_layout.addWidget(grp_restore, 1)

        main_layout.addLayout(top_cards_layout)

        # ── CARD 3: BACKUP HISTORY TABLE ──────────────────────────────────────
        grp_history = QGroupBox("BACKUP HISTORY")
        grp_history.setStyleSheet("QGroupBox { background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 8px; font-weight: 700; color: #1A365D; margin-top: 6px; padding-top: 14px; }")
        h_layout = QVBoxLayout(grp_history)
        h_layout.setContentsMargins(16, 16, 16, 16)

        self.tbl_backups = QTableWidget(0, 4)
        self.tbl_backups.setHorizontalHeaderLabels(["Backup Date", "File Name", "Size", "Actions"])
        self.tbl_backups.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.tbl_backups.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.tbl_backups.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self.tbl_backups.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)

        h_layout.addWidget(self.tbl_backups)
        main_layout.addWidget(grp_history, 1)

        self.load_backup_list()

    def load_backup_list(self):
        self.tbl_backups.setRowCount(0)
        backups_dir = self.fm.backups_dir
        
        if not backups_dir.exists():
            return
        
        zips = sorted(backups_dir.glob("*.zip"), reverse=True)
        if not zips:
            self.tbl_backups.setRowCount(1)
            item_none = QTableWidgetItem("No backup archives available.")
            item_none.setTextAlignment(Qt.AlignCenter)
            self.tbl_backups.setItem(0, 1, item_none)
            return

        for row, z in enumerate(zips):
            self.tbl_backups.insertRow(row)
            mtime = datetime.datetime.fromtimestamp(z.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S")
            size_mb = z.stat().st_size / (1024 * 1024)

            self.tbl_backups.setItem(row, 0, QTableWidgetItem(mtime))
            self.tbl_backups.setItem(row, 1, QTableWidgetItem(z.name))
            self.tbl_backups.setItem(row, 2, QTableWidgetItem(f"{size_mb:.2f} MB"))

            btn_box = QWidget()
            b_layout = QHBoxLayout(btn_box)
            b_layout.setContentsMargins(2, 2, 2, 2)
            b_layout.setSpacing(4)

            btn_folder = QPushButton("Folder")
            btn_folder.setIcon(create_svg_icon("folder", "#2D3748", 14))
            btn_folder.setProperty("class", "btnSecondary")
            btn_folder.setStyleSheet("padding: 4px 9px; font-size: 12px;")
            btn_folder.clicked.connect(lambda _, p=str(z): os.startfile(os.path.dirname(os.path.abspath(p))))

            btn_res = QPushButton("Restore")
            btn_res.setIcon(create_svg_icon("replace", "#2D3748", 14))
            btn_res.setProperty("class", "btnSecondary")
            btn_res.setStyleSheet("padding: 4px 9px; font-size: 12px;")
            btn_res.clicked.connect(lambda _, p=str(z): self.restore_backup_file(p))

            b_layout.addWidget(btn_folder)
            b_layout.addWidget(btn_res)

            self.tbl_backups.setCellWidget(row, 3, btn_box)

    def create_backup(self) -> str:
        try:
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_filename = f"StudentData_Backup_{timestamp}.zip"
            backup_path = self.fm.backups_dir / backup_filename

            with zipfile.ZipFile(backup_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                if self.fm.db_path.exists():
                    zipf.write(self.fm.db_path, arcname="database.sqlite")

                for folder_name in ["photos", "documents", "certificates", "agreements"]:
                    folder_path = self.fm.base_dir / folder_name
                    if folder_path.exists():
                        for root, dirs, files in os.walk(folder_path):
                            for file in files:
                                full_file_path = Path(root) / file
                                rel_path = full_file_path.relative_to(self.fm.base_dir)
                                zipf.write(full_file_path, arcname=str(rel_path))

            # Programmatically verify ZIP exists & is readable
            if not backup_path.exists():
                raise FileNotFoundError("Backup ZIP creation failed on disk.")
            
            with zipfile.ZipFile(backup_path, 'r') as check_zip:
                name_list = check_zip.namelist()
                if "database.sqlite" not in name_list:
                    raise ValueError("Backup ZIP generated is missing database.sqlite!")

            QMessageBox.information(self, "Backup Complete", f"Full system backup successfully created:\n{backup_filename}")
            self.load_backup_list()
            return str(backup_path)
        except Exception as e:
            QMessageBox.critical(self, "Backup Failed", f"Error creating backup: {e}")
            return ""

    def restore_backup(self):
        zip_file, _ = QFileDialog.getOpenFileName(
            self, "Select Backup Zip File", str(self.fm.backups_dir), "Zip Files (*.zip)"
        )
        if zip_file:
            self.restore_backup_file(zip_file)

    def restore_backup_file(self, zip_path: str):
        if not zip_path or not os.path.exists(zip_path):
            QMessageBox.warning(self, "Restore Error", "Selected backup file could not be found.")
            return

        confirm = QMessageBox.question(
            self, "Confirm Restore",
            "Restoring this backup will replace the current StudentData.\n"
            "An automatic safety backup will be created before proceeding.\n\n"
            "Do you want to continue?",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if confirm != QMessageBox.Yes:
            return

        try:
            # 1. Automatic safety backup of current data
            safety_file = self.create_backup()

            # 2. Extract backup contents over base_dir
            with zipfile.ZipFile(zip_path, 'r') as zipf:
                zipf.extractall(self.fm.base_dir)

            # 3. Re-initialize and reconnect database
            self.db.init_db()

            QMessageBox.information(
                self, "Restore Complete",
                f"Data restored successfully from:\n{os.path.basename(zip_path)}\n\n"
                f"Safety backup created at:\n{os.path.basename(safety_file) if safety_file else 'N/A'}"
            )
            self.load_backup_list()
        except Exception as e:
            QMessageBox.critical(self, "Restore Failed", f"Error restoring backup archive:\n{e}")

