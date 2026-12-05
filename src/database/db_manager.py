import sqlite3
import datetime
import json
import os
from pathlib import Path
from typing import List, Dict, Any, Optional

MONTH_NAMES = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December"
]

class DatabaseManager:
    def __init__(self, db_path: Path):
        self.db_path = str(db_path)
        self.init_db()

    def get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self):
        """Creates SQLite database tables if they do not exist."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS students (
                student_id TEXT PRIMARY KEY,
                app_no TEXT,
                app_date TEXT,
                batch_no TEXT,
                name TEXT,
                father_name TEXT,
                sex TEXT,
                dob TEXT,
                mobile TEXT,
                email TEXT,
                education TEXT,
                course_preferred TEXT,
                branch_preferred TEXT,
                batch_preferred TEXT,
                hostel_facility TEXT,
                payment_preference TEXT,
                address TEXT,
                photo_path TEXT,
                total_fee REAL DEFAULT 0.0,
                status TEXT DEFAULT 'Active',
                course_start_date TEXT,
                course_end_date TEXT,
                cert_issued TEXT DEFAULT 'No',
                cert_date TEXT,
                cert_no TEXT,
                cert_copy_path TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS fee_payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT NOT NULL,
                payment_date TEXT,
                amount REAL NOT NULL,
                payment_mode TEXT,
                receipt_no TEXT,
                remarks TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
            )
            """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS placements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT NOT NULL,
                company_num INTEGER NOT NULL,
                interview_attended TEXT,
                interview_date TEXT,
                company_name TEXT,
                interview_result TEXT,
                joined TEXT,
                joined_date TEXT,
                salary TEXT,
                position TEXT,
                agreement_path TEXT,
                UNIQUE(student_id, company_num),
                FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
            )
            """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS hostel_records (
                student_id TEXT PRIMARY KEY,
                hostel_required TEXT DEFAULT 'No',
                joining_date TEXT,
                hostel_fee REAL DEFAULT 0.0,
                hostel_paid REAL DEFAULT 0.0,
                last_payment_date TEXT,
                remarks TEXT,
                FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
            )
            """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS course_reviews (
                student_id TEXT PRIMARY KEY,
                review_posted TEXT DEFAULT 'No',
                review_date TEXT,
                platform TEXT,
                review_link TEXT,
                remarks TEXT,
                FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
            )
            """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS student_documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT NOT NULL,
                doc_name TEXT NOT NULL,
                file_path TEXT NOT NULL,
                uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(student_id, doc_name),
                FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
            )
            """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS receipts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                receipt_no TEXT,
                date TEXT,
                student_id TEXT,
                student TEXT,
                amount REAL,
                amount_words TEXT,
                towards TEXT,
                payment_mode TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """)

            # Safe migration: Ensure student_id column exists if table was created previously without it
            cursor.execute("PRAGMA table_info(receipts)")
            columns = [column[1] for column in cursor.fetchall()]
            if "student_id" not in columns:
                cursor.execute("ALTER TABLE receipts ADD COLUMN student_id TEXT")

            conn.commit()

    def generate_next_student_id(self) -> str:
        current_year = datetime.datetime.now().year
        prefix = f"NPC-{current_year}-"
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT student_id FROM students WHERE student_id LIKE ? ORDER BY student_id DESC LIMIT 1", (f"{prefix}%",))
            row = cursor.fetchone()
            
            if row and row["student_id"]:
                try:
                    last_num = int(row["student_id"].split("-")[-1])
                    next_num = last_num + 1
                except ValueError:
                    next_num = 1
            else:
                next_num = 1
                
            return f"{prefix}{next_num:04d}"

    def save_or_update_student(self, data: Dict[str, Any]) -> str:
        student_id = data.get("student_id")
        if not student_id:
            student_id = self.generate_next_student_id()
            data["student_id"] = student_id
            is_new = True
        else:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT student_id FROM students WHERE student_id = ?", (student_id,))
                is_new = cursor.fetchone() is None

        with self.get_connection() as conn:
            cursor = conn.cursor()
            if is_new:
                cursor.execute("""
                INSERT INTO students (
                    student_id, app_no, app_date, batch_no, name, father_name, sex, dob, mobile,
                    email, education, course_preferred, branch_preferred, batch_preferred,
                    hostel_facility, payment_preference, address, photo_path, total_fee,
                    status, course_start_date, course_end_date, cert_issued, cert_date, cert_no, cert_copy_path
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    student_id,
                    data.get("app_no", ""),
                    data.get("app_date", ""),
                    data.get("batch_no", ""),
                    data.get("name", ""),
                    data.get("father_name", ""),
                    data.get("sex", ""),
                    data.get("dob", ""),
                    data.get("mobile", ""),
                    data.get("email", ""),
                    data.get("education", ""),
                    data.get("course_preferred", ""),
                    data.get("branch_preferred", ""),
                    data.get("batch_preferred", ""),
                    data.get("hostel_facility", ""),
                    data.get("payment_preference", ""),
                    data.get("address", ""),
                    data.get("photo_path", ""),
                    float(data.get("total_fee", 0.0) or 0.0),
                    data.get("status", "Active"),
                    data.get("course_start_date", ""),
                    data.get("course_end_date", ""),
                    data.get("cert_issued", "No"),
                    data.get("cert_date", ""),
                    data.get("cert_no", ""),
                    data.get("cert_copy_path", "")
                ))
            else:
                cursor.execute("""
                UPDATE students SET
                    app_no = COALESCE(NULLIF(?, ''), app_no),
                    app_date = COALESCE(NULLIF(?, ''), app_date),
                    batch_no = COALESCE(NULLIF(?, ''), batch_no),
                    name = ?,
                    father_name = ?,
                    sex = ?,
                    dob = ?,
                    mobile = ?,
                    email = ?,
                    education = ?,
                    course_preferred = ?,
                    branch_preferred = ?,
                    batch_preferred = ?,
                    hostel_facility = ?,
                    payment_preference = ?,
                    address = ?,
                    photo_path = ?,
                    total_fee = ?,
                    status = ?,
                    course_start_date = ?,
                    course_end_date = ?,
                    cert_issued = ?,
                    cert_date = ?,
                    cert_no = ?,
                    cert_copy_path = COALESCE(NULLIF(?, ''), cert_copy_path)
                WHERE student_id = ?
                """, (
                    data.get("app_no", ""),
                    data.get("app_date", ""),
                    data.get("batch_no", ""),
                    data.get("name", ""),
                    data.get("father_name", ""),
                    data.get("sex", ""),
                    data.get("dob", ""),
                    data.get("mobile", ""),
                    data.get("email", ""),
                    data.get("education", ""),
                    data.get("course_preferred", ""),
                    data.get("branch_preferred", ""),
                    data.get("batch_preferred", ""),
                    data.get("hostel_facility", ""),
                    data.get("payment_preference", ""),
                    data.get("address", ""),
                    data.get("photo_path", ""),
                    float(data.get("total_fee", 0.0) or 0.0),
                    data.get("status", "Active"),
                    data.get("course_start_date", ""),
                    data.get("course_end_date", ""),
                    data.get("cert_issued", "No"),
                    data.get("cert_date", ""),
                    data.get("cert_no", ""),
                    data.get("cert_copy_path", ""),
                    student_id
                ))
            
            conn.commit()
        return student_id

    def delete_student_cascade(self, student_id: str, file_manager=None) -> bool:
        """
        Permanently deletes a student and all associated records and physical disk files.
        Guarantees that deleting NPC-2026-0003 leaves all other students 100% untouched.
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("SELECT student_id, photo_path, cert_copy_path FROM students WHERE student_id = ?", (student_id,))
            student_row = cursor.fetchone()
            if not student_row:
                return False

            # Collect files to remove from disk
            files_to_delete = []
            if student_row["photo_path"]:
                files_to_delete.append(student_row["photo_path"])
            if student_row["cert_copy_path"]:
                files_to_delete.extend(self._decode_paths(student_row["cert_copy_path"]))

            cursor.execute("SELECT agreement_path FROM placements WHERE student_id = ?", (student_id,))
            for p in cursor.fetchall():
                if p["agreement_path"]:
                    files_to_delete.append(p["agreement_path"])

            cursor.execute("SELECT file_path FROM student_documents WHERE student_id = ?", (student_id,))
            for d in cursor.fetchall():
                if d["file_path"]:
                    files_to_delete.extend(self._decode_paths(d["file_path"]))

            # Delete physical files cleanly
            for fp in files_to_delete:
                try:
                    if fp and os.path.exists(fp):
                        os.remove(fp)
                except Exception as e:
                    print(f"Error removing file {fp}: {e}")

            # Delete SQL database records for this student_id ONLY
            cursor.execute("DELETE FROM fee_payments WHERE student_id = ?", (student_id,))
            cursor.execute("DELETE FROM placements WHERE student_id = ?", (student_id,))
            cursor.execute("DELETE FROM hostel_records WHERE student_id = ?", (student_id,))
            cursor.execute("DELETE FROM course_reviews WHERE student_id = ?", (student_id,))
            cursor.execute("DELETE FROM student_documents WHERE student_id = ?", (student_id,))
            cursor.execute("DELETE FROM students WHERE student_id = ?", (student_id,))
            
            conn.commit()
            return True

    def add_fee_payment(self, student_id: str, date: str, amount: float, mode: str, receipt_no: str = "", remarks: str = "") -> int:
        if amount <= 0:
            return 0
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
            INSERT INTO fee_payments (student_id, payment_date, amount, payment_mode, receipt_no, remarks)
            VALUES (?, ?, ?, ?, ?, ?)
            """, (student_id, date, float(amount), mode, receipt_no, remarks))
            conn.commit()
            return cursor.lastrowid

    def get_fee_payments(self, student_id: str) -> List[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM fee_payments WHERE student_id = ? ORDER BY id ASC", (student_id,))
            payments = []
            for row in cursor.fetchall():
                p = dict(row)
                dt_str = p.get("payment_date", "")
                month_name = ""
                if dt_str:
                    try:
                        m_idx = int(dt_str.split("-")[1])
                        month_name = MONTH_NAMES[m_idx - 1]
                    except Exception:
                        month_name = ""
                p["payment_month"] = month_name
                payments.append(p)
            return payments

    def get_student_total_paid(self, student_id: str) -> float:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT SUM(amount) as total FROM fee_payments WHERE student_id = ?", (student_id,))
            row = cursor.fetchone()
            return float(row["total"] or 0.0) if row else 0.0

    def save_placement_record(self, student_id: str, company_num: int, data: Dict[str, Any]):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
            INSERT INTO placements (
                student_id, company_num, interview_attended, interview_date, company_name,
                interview_result, joined, joined_date, salary, position, agreement_path
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(student_id, company_num) DO UPDATE SET
                interview_attended = excluded.interview_attended,
                interview_date = excluded.interview_date,
                company_name = excluded.company_name,
                interview_result = excluded.interview_result,
                joined = excluded.joined,
                joined_date = excluded.joined_date,
                salary = excluded.salary,
                position = excluded.position,
                agreement_path = COALESCE(NULLIF(excluded.agreement_path, ''), placements.agreement_path)
            """, (
                student_id,
                company_num,
                data.get("interview_attended", "No"),
                data.get("interview_date", ""),
                data.get("company_name", ""),
                data.get("interview_result", ""),
                data.get("joined", "No"),
                data.get("joined_date", ""),
                data.get("salary", ""),
                data.get("position", ""),
                data.get("agreement_path", "")
            ))
            conn.commit()

    def get_placements(self, student_id: str) -> Dict[int, Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM placements WHERE student_id = ?", (student_id,))
            records = {}
            for row in cursor.fetchall():
                d = dict(row)
                records[d["company_num"]] = d
            return records

    def save_hostel_record(self, student_id: str, data: Dict[str, Any]):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
            INSERT INTO hostel_records (
                student_id, hostel_required, joining_date, hostel_fee, hostel_paid, last_payment_date, remarks
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(student_id) DO UPDATE SET
                hostel_required = excluded.hostel_required,
                joining_date = excluded.joining_date,
                hostel_fee = excluded.hostel_fee,
                hostel_paid = excluded.hostel_paid,
                last_payment_date = excluded.last_payment_date,
                remarks = excluded.remarks
            """, (
                student_id,
                data.get("hostel_required", "No"),
                data.get("joining_date", ""),
                float(data.get("hostel_fee", 0.0) or 0.0),
                float(data.get("hostel_paid", 0.0) or 0.0),
                data.get("last_payment_date", ""),
                data.get("remarks", "")
            ))
            conn.commit()

    def get_hostel_record(self, student_id: str) -> Dict[str, Any]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM hostel_records WHERE student_id = ?", (student_id,))
            row = cursor.fetchone()
            return dict(row) if row else {}

    def save_course_review(self, student_id: str, data: Dict[str, Any]):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
            INSERT INTO course_reviews (
                student_id, review_posted, review_date, platform, review_link, remarks
            ) VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(student_id) DO UPDATE SET
                review_posted = excluded.review_posted,
                review_date = excluded.review_date,
                platform = excluded.platform,
                review_link = excluded.review_link,
                remarks = excluded.remarks
            """, (
                student_id,
                data.get("review_posted", "No"),
                data.get("review_date", ""),
                data.get("platform", ""),
                data.get("review_link", ""),
                data.get("remarks", "")
            ))
            conn.commit()

    def get_course_review(self, student_id: str) -> Dict[str, Any]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM course_reviews WHERE student_id = ?", (student_id,))
            row = cursor.fetchone()
            return dict(row) if row else {}

    @staticmethod
    def _encode_paths(file_path) -> str:
        """Encodes one or more file paths as a JSON array string.
        Stores ["path1", "path2"] in the TEXT field.
        A single path is still stored as a JSON array with one element."""
        if isinstance(file_path, (list, tuple)):
            paths = [str(p).strip() for p in file_path if p and str(p).strip()]
        else:
            s = str(file_path or "").strip()
            paths = [s] if s else []
        return json.dumps(paths, ensure_ascii=False)

    @staticmethod
    def _decode_paths(raw: str) -> List[str]:
        """Decodes a file_path field into a List[str].
        Transparently handles three legacy formats:
          1. JSON array:  ["path1", "path2"]   (current format)
          2. Semicolon:   path1;path2           (old format)
          3. Plain path:  /some/single/path     (original single-file format)
        """
        if not raw:
            return []
        raw = raw.strip()
        # Try JSON first
        if raw.startswith("["):
            try:
                decoded = json.loads(raw)
                if isinstance(decoded, list):
                    return [str(p).strip() for p in decoded if p and str(p).strip()]
            except (json.JSONDecodeError, ValueError):
                pass
        # Fallback: semicolon-delimited or plain path
        parts = [p.strip() for p in raw.split(";") if p.strip()]
        return parts

    def save_document_record(self, student_id: str, doc_name: str, file_path):
        """Saves or updates document record. Accepts a single path string or a list of path strings.
        Stores paths as JSON array in the TEXT field for safe multi-file support."""
        path_str = self._encode_paths(file_path)
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
            INSERT INTO student_documents (student_id, doc_name, file_path)
            VALUES (?, ?, ?)
            ON CONFLICT(student_id, doc_name) DO UPDATE SET
                file_path = excluded.file_path,
                uploaded_at = CURRENT_TIMESTAMP
            """, (student_id, doc_name, path_str))
            conn.commit()

    def delete_document_record(self, student_id: str, doc_name: str):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM student_documents WHERE student_id = ? AND doc_name = ?", (student_id, doc_name))
            conn.commit()

    def get_student_documents(self, student_id: str) -> Dict[str, List[str]]:
        """Returns a dict mapping doc_name to a List[str] of file paths.
        Backward-compatible with plain paths, semicolon-delimited, and JSON arrays."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT doc_name, file_path FROM student_documents WHERE student_id = ?", (student_id,))
            result = {}
            for row in cursor.fetchall():
                doc_n = row["doc_name"]
                raw_p = row["file_path"] or ""
                result[doc_n] = self._decode_paths(raw_p)
            return result

    def get_student_certificate_files(self, student_id: str) -> List[str]:
        """Returns a list of certificate copy file paths for a student.
        Backward-compatible with plain paths, semicolon-delimited, and JSON arrays."""
        student = self.get_student_by_id(student_id)
        if not student:
            return []
        raw_p = student.get("cert_copy_path", "") or ""
        return self._decode_paths(raw_p)

    def save_student_certificate_files(self, student_id: str, file_paths):
        """Updates cert_copy_path for a student with JSON-encoded file paths."""
        path_str = self._encode_paths(file_paths)
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE students SET cert_copy_path = ? WHERE student_id = ?", (path_str, student_id))
            conn.commit()

    def get_student_by_id(self, student_id: str) -> Optional[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM students WHERE student_id = ?", (student_id,))
            row = cursor.fetchone()
            if not row:
                return None
            student = dict(row)
            student["paid_amount"] = self.get_student_total_paid(student_id)
            student["balance_amount"] = float(student["total_fee"]) - student["paid_amount"]
            return student

    def get_all_students(self, search_query: str = "") -> List[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            if search_query.strip():
                pattern = f"%{search_query.strip()}%"
                cursor.execute("""
                SELECT DISTINCT s.* FROM students s
                LEFT JOIN placements p ON s.student_id = p.student_id
                WHERE s.student_id LIKE ? OR s.name LIKE ? OR s.mobile LIKE ?
                   OR s.app_no LIKE ? OR s.batch_no LIKE ? OR s.course_preferred LIKE ?
                   OR s.status LIKE ? OR p.company_name LIKE ?
                ORDER BY s.student_id DESC, s.created_at DESC
                """, (pattern, pattern, pattern, pattern, pattern, pattern, pattern, pattern))
            else:
                cursor.execute("SELECT * FROM students ORDER BY student_id DESC, created_at DESC")
            
            students = []
            for row in cursor.fetchall():
                st = dict(row)
                paid = self.get_student_total_paid(st["student_id"])
                st["paid_amount"] = paid
                st["balance_amount"] = float(st["total_fee"]) - paid
                students.append(st)
            return students

    def get_dashboard_stats(self) -> Dict[str, Any]:
        now = datetime.datetime.now()
        month_prefix = f"{now.year}-{now.month:02d}"

        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("SELECT COUNT(*) as count FROM students")
            total_students = cursor.fetchone()["count"]
            
            cursor.execute("SELECT COUNT(*) as count FROM students WHERE app_date LIKE ? OR created_at LIKE ?", (f"{month_prefix}%", f"{month_prefix}%"))
            new_this_month = cursor.fetchone()["count"]
            
            cursor.execute("SELECT SUM(amount) as sum_amt FROM fee_payments WHERE payment_date LIKE ?", (f"{month_prefix}%",))
            fees_this_month = cursor.fetchone()["sum_amt"] or 0.0
            
            cursor.execute("SELECT SUM(total_fee) as sum_total FROM students")
            sum_total_fees = cursor.fetchone()["sum_total"] or 0.0
            
            cursor.execute("SELECT SUM(amount) as sum_paid FROM fee_payments")
            sum_total_paid = cursor.fetchone()["sum_paid"] or 0.0
            fees_balance = sum_total_fees - sum_total_paid
            
            cursor.execute("SELECT COUNT(*) as count FROM students WHERE cert_issued = 'Yes'")
            certs_issued = cursor.fetchone()["count"]
            
            # RULE: Students Placed counts ONLY students having at least one placement record where Joined = Yes
            cursor.execute("SELECT COUNT(DISTINCT student_id) as count FROM placements WHERE joined = 'Yes'")
            students_placed = cursor.fetchone()["count"]

            return {
                "total_students": total_students,
                "new_this_month": new_this_month,
                "fees_collected_this_month": fees_this_month,
                "fees_balance": fees_balance,
                "certificates_issued": certs_issued,
                "students_placed": students_placed
            }

    def get_monthly_fee_report(self, year: int, month: int) -> Dict[str, Any]:
        month_str = f"{year}-{month:02d}"
        month_name = MONTH_NAMES[month - 1]

        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
            SELECT fp.payment_date, fp.amount, fp.payment_mode, fp.receipt_no, fp.remarks,
                   s.student_id, s.name, s.course_preferred, s.total_fee
            FROM fee_payments fp
            JOIN students s ON fp.student_id = s.student_id
            WHERE fp.payment_date LIKE ?
            ORDER BY fp.payment_date ASC
            """, (f"{month_str}%",))
            payments = []
            grouped_map = {}
            for row in cursor.fetchall():
                p = dict(row)
                p["payment_month"] = month_name
                payments.append(p)

                st_id = p["student_id"]
                if st_id not in grouped_map:
                    grouped_map[st_id] = {
                        "student_id": st_id,
                        "name": p.get("name", ""),
                        "course_preferred": p.get("course_preferred", ""),
                        "total_fee": float(p.get("total_fee") or 0.0),
                        "paid_in_month": 0.0,
                        "num_payments_in_month": 0,
                        "payments_in_month": [],
                    }
                grouped_map[st_id]["paid_in_month"] += float(p["amount"])
                grouped_map[st_id]["num_payments_in_month"] += 1
                grouped_map[st_id]["payments_in_month"].append(p)

            grouped_students = list(grouped_map.values())
            for st in grouped_students:
                st_id = st["student_id"]
                st["paid_all_time"] = self.get_student_total_paid(st_id)
                st["balance_all_time"] = st["total_fee"] - st["paid_all_time"]
                st["payments_all_time"] = self.get_fee_payments(st_id)

            total_amount = sum(p["amount"] for p in payments)
            unique_students = len(grouped_students)
            
            cursor.execute("SELECT SUM(total_fee) as total_fee FROM students")
            total_fees_sum = cursor.fetchone()["total_fee"] or 0.0
            cursor.execute("SELECT SUM(amount) as paid_fee FROM fee_payments")
            total_paid_sum = cursor.fetchone()["paid_fee"] or 0.0
            outstanding = total_fees_sum - total_paid_sum

            return {
                "year": year,
                "month": month,
                "month_name": month_name,
                "total_collection": total_amount,
                "students_paid_count": unique_students,
                "num_payments": len(payments),
                "outstanding_fees": outstanding,
                "payments": payments,
                "grouped_students": grouped_students
            }

    def get_all_12_months_student_registration_analytics(self, year: int) -> Dict[str, Any]:
        """
        Returns monthly new student registration count for ALL 12 months (Jan to Dec)
        based strictly on the student's registration/admission date (`app_date`).
        If app_date is blank, falls back to created_at timestamp.
        """
        months_list = []
        total_year_registrations = 0

        with self.get_connection() as conn:
            cursor = conn.cursor()
            for m in range(1, 13):
                month_str = f"{year}-{m:02d}"
                cursor.execute("""
                SELECT COUNT(*) as count
                FROM students
                WHERE app_date LIKE ? OR ( (app_date IS NULL OR app_date = '') AND created_at LIKE ? )
                """, (f"{month_str}%", f"{month_str}%"))
                count = cursor.fetchone()["count"]
                total_year_registrations += count

                months_list.append({
                    "month_num": m,
                    "month": MONTH_NAMES[m - 1],
                    "students_registered": count
                })

        return {
            "year": year,
            "months": months_list,
            "total_students_registered": total_year_registrations
        }

    def get_all_12_months_fee_analytics(self, year: int) -> Dict[str, Any]:
        """Returns fee collection summary for ALL 12 months (Jan to Dec), including ₹0 months and Year Totals."""
        months_list = []
        total_year_collection = 0.0
        all_paid_students = set()
        total_year_payments = 0

        with self.get_connection() as conn:
            cursor = conn.cursor()
            for m in range(1, 13):
                month_str = f"{year}-{m:02d}"
                cursor.execute("""
                SELECT fp.amount, fp.student_id
                FROM fee_payments fp
                WHERE fp.payment_date LIKE ?
                """, (f"{month_str}%",))
                rows = cursor.fetchall()
                
                total = sum(r["amount"] for r in rows)
                paid_students = set(r["student_id"] for r in rows)
                num_payments = len(rows)

                total_year_collection += total
                all_paid_students.update(paid_students)
                total_year_payments += num_payments

                months_list.append({
                    "month_num": m,
                    "month": MONTH_NAMES[m - 1],
                    "total_collection": total,
                    "students_paid": len(paid_students),
                    "num_payments": num_payments
                })

        return {
            "year": year,
            "months": months_list,
            "total_year_collection": total_year_collection,
            "total_students_paid": len(all_paid_students),
            "total_num_payments": total_year_payments
        }

    def get_all_12_months_placement_analytics(self, year: int) -> Dict[str, Any]:
        """Returns monthly placement counts for ALL 12 months based strictly on Company Joined Date when Joined = Yes."""
        months_list = []
        all_joined_students = set()

        with self.get_connection() as conn:
            cursor = conn.cursor()
            for m in range(1, 13):
                month_str = f"{year}-{m:02d}"
                cursor.execute("""
                SELECT DISTINCT student_id
                FROM placements
                WHERE joined = 'Yes' AND joined_date LIKE ?
                """, (f"{month_str}%",))
                rows = cursor.fetchall()
                joined_set = set(r["student_id"] for r in rows)
                all_joined_students.update(joined_set)

                months_list.append({
                    "month_num": m,
                    "month": MONTH_NAMES[m - 1],
                    "students_joined": len(joined_set)
                })

        return {
            "year": year,
            "months": months_list,
            "total_students_joined": len(all_joined_students)
        }

    def get_placements_filtered(self, year: int = None, month: int = None, company_filter: str = "") -> Dict[str, Any]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            query = """
            SELECT p.*, s.name as student_name, s.course_preferred
            FROM placements p
            JOIN students s ON p.student_id = s.student_id
            WHERE p.joined = 'Yes'
            """
            params = []
            
            if year and month:
                month_str = f"{year}-{month:02d}"
                query += " AND p.joined_date LIKE ?"
                params.append(f"{month_str}%")
            elif year:
                query += " AND p.joined_date LIKE ?"
                params.append(f"{year}-%")

            if company_filter.strip():
                query += " AND p.company_name LIKE ?"
                params.append(f"%{company_filter.strip()}%")

            query += " ORDER BY p.joined_date DESC"
            cursor.execute(query, params)
            records = [dict(r) for r in cursor.fetchall()]

            total_joined = len(records)
            unique_companies = len(set(r["company_name"] for r in records if r.get("company_name")))
            
            salaries = []
            for r in records:
                s_str = r.get("salary", "").replace("₹", "").replace(",", "").strip()
                try:
                    if s_str:
                        salaries.append(float(s_str))
                except Exception:
                    pass
            
            avg_salary = (sum(salaries) / len(salaries)) if salaries else 0.0

            return {
                "records": records,
                "total_joined": total_joined,
                "total_companies": unique_companies,
                "avg_salary": avg_salary
            }

    def get_next_receipt_no(self) -> str:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT receipt_no FROM receipts ORDER BY id DESC LIMIT 1")
            row = cursor.fetchone()
            if not row or not row[0]:
                return "NPC/26-27/1001"
            last_no = str(row[0]).strip()
            try:
                parts = last_no.rsplit("/", 2)
                if len(parts) == 3 and parts[2].isdigit():
                    return f"{parts[0]}/{parts[1]}/{int(parts[2]) + 1}"
            except Exception:
                pass
            return "NPC/26-27/1001"

    def save_receipt_record(self, data: Dict[str, Any]) -> int:
        receipt_no = data.get("receipt_no", "")
        date = data.get("date", "")
        student_id = data.get("student_id", "")
        student = data.get("student", "")
        amount = float(data.get("amount", 0.0) or 0.0)
        amount_words = data.get("amount_words", "")
        towards = data.get("towards", "")
        payment_mode = data.get("payment_mode", "")
        created_at = data.get("created_at") or datetime.datetime.now().isoformat(timespec="seconds")

        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
            INSERT INTO receipts (receipt_no, date, student_id, student, amount, amount_words, towards, payment_mode, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (receipt_no, date, student_id, student, amount, amount_words, towards, payment_mode, created_at))
            conn.commit()
            return cursor.lastrowid

    def get_all_receipts(self, search_query: str = "") -> List[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            if search_query.strip():
                pattern = f"%{search_query.strip()}%"
                cursor.execute("""
                SELECT * FROM receipts
                WHERE receipt_no LIKE ? OR student_id LIKE ? OR student LIKE ? OR date LIKE ? OR payment_mode LIKE ? OR towards LIKE ?
                ORDER BY id DESC
                """, (pattern, pattern, pattern, pattern, pattern, pattern))
            else:
                cursor.execute("SELECT * FROM receipts ORDER BY id DESC")
            return [dict(row) for row in cursor.fetchall()]

    def get_receipt_by_id(self, receipt_id: int) -> Optional[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM receipts WHERE id = ?", (receipt_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def get_receipt_by_no(self, receipt_no: str) -> Optional[Dict[str, Any]]:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM receipts WHERE receipt_no = ? ORDER BY id DESC LIMIT 1", (receipt_no,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def delete_receipt(self, receipt_id: int) -> bool:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM receipts WHERE id = ?", (receipt_id,))
            conn.commit()
            return cursor.rowcount > 0


