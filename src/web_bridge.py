import sys
import json
import os
import datetime
import zipfile
from pathlib import Path
from typing import Any

from PySide6.QtCore import QObject, Slot
from PySide6.QtWidgets import QFileDialog, QMessageBox

from .utils.pdf_generator import PDFGenerator
from .utils.printer import print_pdf_file
from .utils.file_manager import (
    INSTITUTE_NAME, INSTITUTE_ADDRESS, INSTITUTE_PHONE,
    INSTITUTE_EMAIL, INSTITUTE_WEBSITE, INSTITUTE_TAGLINE,
)


class WebBridge(QObject):
    """Typed JSON boundary between the React renderer and existing Python services."""

    def __init__(self, db_manager, file_manager, parent=None):
        super().__init__(parent)
        self.db = db_manager
        self.fm = file_manager
        self.pdf = PDFGenerator(file_manager, db_manager)
        self.pending_documents = {}
        self.pending_certificates = {}

    def _result(self, value: Any) -> str:
        return json.dumps(value, ensure_ascii=False)

    @Slot(result=str)
    def getLogoPath(self) -> str:
        """Returns the absolute file:// URL for the official logo, usable by QWebEngineView."""
        import os
        path = self.fm.logo_path
        if os.path.exists(path):
            # Convert Windows backslashes to forward slashes for file:// URL
            url_path = path.replace("\\", "/")
            if not url_path.startswith("/"):
                url_path = "/" + url_path
            return self._result(f"file://{url_path}")
        return self._result("")

    @staticmethod
    def _file_info(path: str) -> dict:
        return {"path": path, "name": os.path.basename(path), "exists": bool(path and os.path.exists(path))}

    @Slot(str, result=str)
    def listStudents(self, search: str = "") -> str:
        return self._result(self.db.get_all_students(search or ""))

    @Slot(str, result=str)
    def getStudent(self, student_id: str) -> str:
        student = self.db.get_student_by_id(student_id)
        if student:
            student["payments"] = self.db.get_fee_payments(student_id)
            student["placements"] = self.db.get_placements(student_id)
            student["hostel"] = self.db.get_hostel_record(student_id)
            student["review"] = self.db.get_course_review(student_id)
            student["documents"] = self.db.get_student_documents(student_id)
            student["certificate_files"] = self.db.get_student_certificate_files(student_id)
        return self._result(student)

    @Slot(result=str)
    def getDashboardStats(self) -> str:
        return self._result(self.db.get_dashboard_stats())

    @Slot(str, result=str)
    def deleteStudent(self, student_id: str) -> str:
        return self._result(self.db.delete_student_cascade(student_id, self.fm))

    @Slot(str, result=str)
    def uploadPhoto(self, student_id: str) -> str:
        source = self._choose_file("Select Student Photo")
        if not source:
            return self._result("")
        return self._result(self.fm.save_photo(source, student_id))

    @Slot(result=str)
    def newStudentId(self) -> str:
        return self._result(self.db.generate_next_student_id())

    @Slot(str, result=str)
    def saveStudent(self, payload: str) -> str:
        try:
            data = json.loads(payload)
            data["mobile"] = "".join(ch for ch in str(data.get("mobile", "")) if ch.isdigit())[:10]
            student_id = self.db.save_or_update_student(data)
            pending_docs = self.pending_documents.pop(student_id, {})
            for category, paths in pending_docs.items():
                self.db.save_document_record(student_id, category, paths)
            pending_certs = self.pending_certificates.pop(student_id, [])
            if pending_certs:
                self.db.save_student_certificate_files(student_id, pending_certs)
            for payment in data.get("pending_payments", []):
                self.db.add_fee_payment(student_id, payment.get("payment_date", ""), float(payment.get("amount", 0)), payment.get("payment_mode", "Other"), payment.get("receipt_no", ""), payment.get("remarks", ""))
            if "hostel" in data:
                self.db.save_hostel_record(student_id, data["hostel"])
            if "review" in data:
                self.db.save_course_review(student_id, data["review"])
            for company_num, placement in data.get("placements", {}).items():
                self.db.save_placement_record(student_id, int(company_num), placement)
            return self._result({"ok": True, "student_id": student_id})
        except Exception as error:
            return self._result({"ok": False, "error": str(error)})

    @Slot(str, str, float, str, str, str, result=str)
    def addPayment(self, student_id: str, date: str, amount: float, mode: str, receipt: str, remarks: str) -> str:
        return self._result(self.db.add_fee_payment(student_id, date, amount, mode, receipt, remarks))

    @Slot(str, result=str)
    def getPayments(self, student_id: str) -> str:
        return self._result(self.db.get_fee_payments(student_id))

    @Slot(int, int, result=str)
    def getMonthlyFeeReport(self, year: int, month: int) -> str:
        return self._result(self.db.get_monthly_fee_report(year, month))

    @Slot(int, result=str)
    def getAnnualReports(self, year: int) -> str:
        return self._result({
            "fees": self.db.get_all_12_months_fee_analytics(year),
            "students": self.db.get_all_12_months_student_registration_analytics(year),
            "placements": self.db.get_all_12_months_placement_analytics(year),
        })

    @Slot(str, result=str)
    def getPlacements(self, filters: str = "") -> str:
        values = json.loads(filters or "{}")
        return self._result(self.db.get_placements_filtered(values.get("year"), values.get("month"), values.get("company", "")))

    @Slot(result=str)
    def getSettings(self) -> str:
        return self._result({"institute_name": INSTITUTE_NAME, "address": INSTITUTE_ADDRESS, "phone": INSTITUTE_PHONE, "email": INSTITUTE_EMAIL, "website": INSTITUTE_WEBSITE, "tagline": INSTITUTE_TAGLINE, "data_dir": str(self.fm.base_dir), "db_path": str(self.fm.db_path)})

    @Slot(result=str)
    def createBackup(self) -> str:
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        path = self.fm.backups_dir / f"StudentData_Backup_{timestamp}.zip"
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
            if self.fm.db_path.exists():
                archive.write(self.fm.db_path, arcname="database.sqlite")
            for folder in ("photos", "documents", "certificates", "agreements"):
                directory = self.fm.base_dir / folder
                if directory.exists():
                    for item in directory.rglob("*"):
                        if item.is_file():
                            archive.write(item, arcname=str(item.relative_to(self.fm.base_dir)))
        return self._result(str(path))

    @Slot(result=str)
    def restoreBackup(self) -> str:
        source, _ = QFileDialog.getOpenFileName(None, "Select Backup Zip File", str(self.fm.backups_dir), "Zip Files (*.zip)")
        if not source:
            return self._result(False)
        safety = self.createBackup()
        try:
            with zipfile.ZipFile(source, "r") as archive:
                if "database.sqlite" not in archive.namelist():
                    raise ValueError("Backup archive does not contain database.sqlite")
                archive.extractall(self.fm.base_dir)
            self.db.init_db()
            return self._result({"restored": True, "safety_backup": json.loads(safety)})
        except Exception as error:
            return self._result({"restored": False, "error": str(error)})

    @Slot(str, result=str)
    def generateStudentPdf(self, student_id: str) -> str:
        try:
            path = self.pdf.generate_student_master_record(student_id)
            return self._result({"ok": True, "path": path})
        except Exception as error:
            return self._result({"ok": False, "error": str(error)})

    @Slot(str, result=str)
    def printStudent(self, student_id: str) -> str:
        try:
            path = self.pdf.generate_student_master_record(student_id)
            res = print_pdf_file(path, None)
            return self._result({"ok": True, "path": path, "printed": res})
        except Exception as error:
            return self._result({"ok": False, "error": str(error)})

    @Slot(result=str)
    def openDataFolder(self) -> str:
        os.startfile(str(self.fm.base_dir))
        return self._result(True)

    @Slot(str, result=str)
    def listDocuments(self, student_id: str) -> str:
        documents = self.db.get_student_documents(student_id)
        for category, paths in self.pending_documents.get(student_id, {}).items():
            documents[category] = paths
        return self._result({category: [self._file_info(path) for path in paths] for category, paths in documents.items()})

    @Slot(str, result=str)
    def listCertificates(self, student_id: str) -> str:
        files = self.db.get_student_certificate_files(student_id)
        files.extend(self.pending_certificates.get(student_id, []))
        return self._result([self._file_info(path) for path in files])

    def _choose_file(self, title: str) -> str:
        path, _ = QFileDialog.getOpenFileName(None, title, "", "All Files (*.*)")
        return path

    @Slot(str, str, result=str)
    def uploadDocument(self, student_id: str, category: str) -> str:
        source = self._choose_file(f"Upload {category}")
        if not source:
            return self._result(False)
        persisted = self.fm.save_document(source, student_id, category)
        paths = self.db.get_student_documents(student_id).get(category, [])
        if not self.db.get_student_by_id(student_id):
            paths = self.pending_documents.setdefault(student_id, {}).get(category, [])
        paths.append(persisted)
        if self.db.get_student_by_id(student_id):
            self.db.save_document_record(student_id, category, paths)
        else:
            self.pending_documents.setdefault(student_id, {})[category] = paths
        return self._result(True)

    @Slot(str, str, int, result=str)
    def replaceDocument(self, student_id: str, category: str, index: int) -> str:
        source = self._choose_file(f"Replace {category} file")
        if not source:
            return self._result(False)
        paths = self.db.get_student_documents(student_id).get(category, [])
        if not self.db.get_student_by_id(student_id):
            paths = self.pending_documents.setdefault(student_id, {}).get(category, [])
        if not 0 <= index < len(paths):
            return self._result(False)
        paths[index] = self.fm.save_document(source, student_id, category)
        if self.db.get_student_by_id(student_id):
            self.db.save_document_record(student_id, category, paths)
        else:
            self.pending_documents.setdefault(student_id, {})[category] = paths
        return self._result(True)

    @Slot(str, str, int, result=str)
    def removeDocument(self, student_id: str, category: str, index: int) -> str:
        paths = self.db.get_student_documents(student_id).get(category, [])
        if not self.db.get_student_by_id(student_id):
            paths = self.pending_documents.setdefault(student_id, {}).get(category, [])
        if not 0 <= index < len(paths):
            return self._result(False)
        paths.pop(index)
        if paths:
            if self.db.get_student_by_id(student_id):
                self.db.save_document_record(student_id, category, paths)
            else:
                self.pending_documents.setdefault(student_id, {})[category] = paths
        else:
            if self.db.get_student_by_id(student_id):
                self.db.delete_document_record(student_id, category)
            else:
                self.pending_documents.setdefault(student_id, {}).pop(category, None)
        return self._result(True)

    @Slot(str, result=str)
    def uploadCertificate(self, student_id: str) -> str:
        source = self._choose_file("Upload Certificate Copy")
        if not source:
            return self._result(False)
        paths = self.db.get_student_certificate_files(student_id)
        if not self.db.get_student_by_id(student_id):
            paths = self.pending_certificates.setdefault(student_id, [])
        paths.append(self.fm.save_certificate_copy(source, student_id))
        if self.db.get_student_by_id(student_id):
            self.db.save_student_certificate_files(student_id, paths)
        return self._result(True)

    @Slot(str, int, result=str)
    def replaceCertificate(self, student_id: str, index: int) -> str:
        source = self._choose_file("Replace Certificate Copy")
        paths = self.db.get_student_certificate_files(student_id)
        if not self.db.get_student_by_id(student_id):
            paths = self.pending_certificates.setdefault(student_id, [])
        if not source or not 0 <= index < len(paths):
            return self._result(False)
        paths[index] = self.fm.save_certificate_copy(source, student_id)
        if self.db.get_student_by_id(student_id):
            self.db.save_student_certificate_files(student_id, paths)
        else:
            self.pending_certificates[student_id] = paths
        return self._result(True)

    @Slot(str, int, result=str)
    def removeCertificate(self, student_id: str, index: int) -> str:
        paths = self.db.get_student_certificate_files(student_id)
        if not self.db.get_student_by_id(student_id):
            paths = self.pending_certificates.setdefault(student_id, [])
        if not 0 <= index < len(paths):
            return self._result(False)
        paths.pop(index)
        if self.db.get_student_by_id(student_id):
            self.db.save_student_certificate_files(student_id, paths)
        else:
            self.pending_certificates[student_id] = paths
        return self._result(True)

    @Slot(str, result=str)
    def openFile(self, path: str) -> str:
        if path and os.path.exists(path):
            os.startfile(os.path.abspath(path))
            return self._result(True)
        QMessageBox.warning(None, "File Missing", f"File could not be found:\n{path}")
        return self._result(False)

    @Slot(str, result=str)
    def openFolder(self, path: str) -> str:
        if path and os.path.exists(path):
            os.startfile(os.path.dirname(os.path.abspath(path)))
            return self._result(True)
        QMessageBox.warning(None, "Folder Missing", f"Folder could not be found for:\n{path}")
        return self._result(False)

    def _get_receipt_exe_path(self) -> Path:
        """
        Resolves the absolute path to the Receipt application executable (or Python runner script).
        Prioritizes dist/NewPremierCNC_StudentManagement/NewPremierReceipt.exe so the exact rebuilt EXE is launched.
        """
        candidates = []

        # 1. Check inside PyInstaller frozen bundle directory
        if getattr(sys, 'frozen', False):
            exe_dir = Path(sys.executable).parent
            meipass = Path(getattr(sys, '_MEIPASS', exe_dir))
            candidates.extend([
                exe_dir / "NewPremierReceipt.exe",
                exe_dir / "_internal" / "src" / "receipt_app" / "NewPremierReceipt.exe",
                meipass / "src" / "receipt_app" / "NewPremierReceipt.exe",
                meipass / "NewPremierReceipt.exe",
            ])

        # 2. Check project root / dist / NewPremierCNC_StudentManagement
        project_root = Path(__file__).resolve().parent.parent
        candidates.extend([
            project_root / "dist" / "NewPremierCNC_StudentManagement" / "NewPremierReceipt.exe",
            project_root / "dist" / "NewPremierReceipt.exe",
            project_root / "src" / "receipt_app" / "NewPremierReceipt.exe",
            project_root / "NewPremierReceipt.exe",
        ])

        for c in candidates:
            if c.exists() and c.is_file() and c.name.lower() == "newpremierreceipt.exe":
                return c.resolve()

        # Fallback to dev mode python script execution if python script exists and not frozen
        script_path = project_root / "src" / "receipt_app" / "receipt_app.py"
        if script_path.exists() and not getattr(sys, 'frozen', False):
            return script_path.resolve()

        return None

    @Slot(str, result=str)
    def launchReceiptApp(self, payload: str = "") -> str:
        """Launches the standalone Receipt application (NewPremierReceipt.exe or receipt_app.py)."""
        import subprocess
        try:
            exe_path = self._get_receipt_exe_path()
            if not exe_path or not exe_path.exists():
                expected_dir = Path(sys.executable).parent if getattr(sys, 'frozen', False) else Path(__file__).resolve().parent.parent / "src" / "receipt_app"
                expected_path = expected_dir / "NewPremierReceipt.exe"
                err_msg = f"Receipt Application executable could not be found!\nExpected location:\n{expected_path}"
                print(f"[ERROR] {err_msg}")
                QMessageBox.critical(None, "Receipt App Missing", err_msg)
                return self._result({"ok": False, "error": err_msg})

            db_path = str(self.fm.db_path)
            cwd = str(exe_path.parent)

            print(f"[INFO] Launching Receipt Application from: {exe_path} (CWD: {cwd})")

            if exe_path.suffix.lower() == ".exe":
                cmd = [str(exe_path), "--db", db_path]
                if payload.strip():
                    cmd.extend(["--data", payload])
            else:
                cmd = [sys.executable, str(exe_path), "--db", db_path]
                if payload.strip():
                    cmd.extend(["--data", payload])

            subprocess.Popen(cmd, cwd=cwd)
            return self._result({"ok": True, "path": str(exe_path)})
        except Exception as error:
            err_str = f"Failed to launch Receipt application:\n{error}"
            print(f"[ERROR] {err_str}")
            QMessageBox.critical(None, "Launch Error", err_str)
            return self._result({"ok": False, "error": str(error)})

    @Slot(result=str)
    def getNextReceiptNo(self) -> str:
        return self._result(self.db.get_next_receipt_no())

    @Slot(str, result=str)
    def getReceipts(self, search: str = "") -> str:
        return self._result(self.db.get_all_receipts(search or ""))

    @Slot(str, result=str)
    def saveReceiptRecord(self, payload: str) -> str:
        try:
            data = json.loads(payload)
            receipt_id = self.db.save_receipt_record(data)
            return self._result({"ok": True, "id": receipt_id})
        except Exception as error:
            return self._result({"ok": False, "error": str(error)})

    @Slot(str, result=str)
    def generateReceiptPdf(self, payload_or_identifier: str) -> str:
        """Generates an A5 Landscape receipt PDF file."""
        try:
            from .receipt_app.receipt_app import generate_receipt_pdf_file
            data = {}
            if payload_or_identifier.strip().startswith("{"):
                data = json.loads(payload_or_identifier)
            else:
                rec = None
                if payload_or_identifier.isdigit():
                    rec = self.db.get_receipt_by_id(int(payload_or_identifier))
                if not rec:
                    rec = self.db.get_receipt_by_no(payload_or_identifier)
                if rec:
                    data = rec
                else:
                    return self._result({"ok": False, "error": f"Receipt '{payload_or_identifier}' not found."})

            receipt_no = str(data.get("receipt_no", "Receipt")).replace("/", "-").replace("\\", "-")
            output_filename = f"Receipt_{receipt_no}.pdf"
            output_path = str(self.fm.reports_dir / output_filename)
            pdf_path = generate_receipt_pdf_file(data, output_path)
            return self._result({"ok": True, "path": pdf_path})
        except Exception as error:
            return self._result({"ok": False, "error": str(error)})

    @Slot(str, result=str)
    def printReceiptPdf(self, payload_or_identifier: str) -> str:
        """Generates and prints an A5 Landscape receipt PDF file."""
        try:
            res_str = self.generateReceiptPdf(payload_or_identifier)
            res = json.loads(res_str)
            if not res.get("ok") or not res.get("path"):
                return res_str
            pdf_path = res["path"]
            printed = print_pdf_file(pdf_path, None)
            return self._result({"ok": True, "path": pdf_path, "printed": printed})
        except Exception as error:
            return self._result({"ok": False, "error": str(error)})

    @Slot(int, result=str)
    def deleteReceipt(self, receipt_id: int) -> str:
        """Deletes a receipt record by ID."""
        try:
            success = self.db.delete_receipt(receipt_id)
            return self._result({"ok": success})
        except Exception as error:
            return self._result({"ok": False, "error": str(error)})


