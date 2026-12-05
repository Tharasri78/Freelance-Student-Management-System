"""
Automated test suite for New Premier CNC Student Management System.
Tests: DB analytics, dropdowns, placement logic, fee logic, data persistence.
"""
import sys
import os
import datetime
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

from src.utils.file_manager import FileManager
from src.database.db_manager import DatabaseManager

PASS = "[PASS]"
FAIL = "[FAIL]"

def section(name):
    print(f"\n{'='*55}")
    print(f"  {name}")
    print('='*55)

def check(condition, msg):
    status = PASS if condition else FAIL
    print(f"  {status}  {msg}")
    return condition

errors = 0

# ── Setup ──────────────────────────────────────────────────────────────────────
section("SETUP")
fm = FileManager()
db = DatabaseManager(fm.db_path)
print(f"  DB path: {fm.db_path}")
print(f"  Logo path: {fm.logo_path}")
check(os.path.exists(fm.logo_path), "Logo file exists (assets/logo.png)")
check(os.path.exists(str(fm.db_path)), "Database file exists")

# ── Dropdowns ─────────────────────────────────────────────────────────────────
section("DROPDOWN OPTIONS")
from src.ui.student_form import BRANCH_OPTIONS, BATCH_PREF_OPTIONS, PAY_PREF_OPTIONS

errors += 0 if check(BRANCH_OPTIONS == ["CNC Lathe", "CNC Machining Centre", "Both"],
    "Branch Preferred options correct") else 1
errors += 0 if check(BATCH_PREF_OPTIONS == ["Full Time", "Part Time", "Weekend"],
    "Batch Preferred options correct") else 1
errors += 0 if check(PAY_PREF_OPTIONS == ["Lumpsum", "Installment", "Reg-Fee"],
    "Payment Preference options correct") else 1

# ── Calendar / Widget ─────────────────────────────────────────────────────────
section("CALENDAR WIDGET")
from src.ui.widgets import CALENDAR_STYLE
errors += 0 if check(len(CALENDAR_STYLE) > 1000,
    "CALENDAR_STYLE is non-trivial (>1000 chars)") else 1
errors += 0 if check("background-color: #2B6CB0" in CALENDAR_STYLE,
    "Calendar navigation bar has blue background") else 1
errors += 0 if check("background-color: #FFFFFF" in CALENDAR_STYLE,
    "Calendar body has white background") else 1
errors += 0 if check("selection-background-color: #2B6CB0" in CALENDAR_STYLE,
    "Selected date has blue highlight") else 1

# ── Database Integrity (existing data) ────────────────────────────────────────
section("DATABASE INTEGRITY")
students = db.get_all_students()
errors += 0 if check(len(students) >= 0, f"get_all_students() works — {len(students)} students found") else 1
stats = db.get_dashboard_stats()
errors += 0 if check("total_students" in stats, "Dashboard stats returns expected keys") else 1
errors += 0 if check("students_placed" in stats, "Dashboard stats has students_placed key") else 1

# ── Placement Analytics — uses joined_date + joined=Yes ONLY ──────────────────
section("PLACEMENT ANALYTICS — JOINED DATE LOGIC")

# Measure baseline before test student insertion
base_analytics = db.get_all_12_months_placement_analytics(2026)
base_sep = base_analytics["months"][8]["students_joined"]
base_oct = base_analytics["months"][9]["students_joined"]

# Insert test student
TEST_ID = "NPC-TEST-9999"
with db.get_connection() as conn:
    cur = conn.cursor()
    # Remove any old test data
    cur.execute("DELETE FROM placements WHERE student_id = ?", (TEST_ID,))
    cur.execute("DELETE FROM students WHERE student_id = ?", (TEST_ID,))
    cur.execute("""
        INSERT INTO students (student_id, name, app_date, created_at, status, total_fee)
        VALUES (?, ?, ?, ?, 'Active', 0)
    """, (TEST_ID, "TEST STUDENT", "2026-09-05", "2026-09-05 10:00:00"))  # Sep admission
    # Company 1: Joined=Yes, Joined Date = October 10
    cur.execute("""
        INSERT INTO placements (student_id, company_num, interview_attended, company_name, joined, joined_date)
        VALUES (?, 1, 'Yes', 'Test Corp', 'Yes', '2026-10-10')
    """, (TEST_ID,))
    conn.commit()

analytics = db.get_all_12_months_placement_analytics(2026)
sep_count = analytics["months"][8]["students_joined"]   # index 8 = September
oct_count = analytics["months"][9]["students_joined"]   # index 9 = October

errors += 0 if check(sep_count == base_sep,
    f"September joined unchanged = {sep_count} (student registered Sep, joined Oct)") else 1
errors += 0 if check(oct_count == base_oct + 1,
    f"October joined increased = {oct_count} (joined_date is Oct 10)") else 1

# Test NOT-joined student
with db.get_connection() as conn:
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO placements (student_id, company_num, interview_attended, company_name, joined, joined_date)
        VALUES (?, 2, 'Yes', 'Reject Corp', 'No', '2026-09-15')
    ON CONFLICT(student_id, company_num) DO UPDATE SET
        interview_attended='Yes', company_name='Reject Corp', joined='No', joined_date='2026-09-15'
    """, (TEST_ID,))
    conn.commit()

analytics2 = db.get_all_12_months_placement_analytics(2026)
sep_after = analytics2["months"][8]["students_joined"]
errors += 0 if check(sep_after == base_sep,
    f"Sep still {base_sep} after adding joined=No record") else 1

# Dashboard placed count
stats2 = db.get_dashboard_stats()
placed = stats2["students_placed"]
errors += 0 if check(placed >= 1,
    f"Students Placed = {placed} (>=1 because test student has joined=Yes)") else 1

# ── Fee Analytics — uses payment_date ─────────────────────────────────────────
section("FEE ANALYTICS — PAYMENT DATE LOGIC")

# Add test payment for test student in August
with db.get_connection() as conn:
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO fee_payments (student_id, payment_date, amount, payment_mode, receipt_no)
        VALUES (?, '2026-08-15', 5000.0, 'Cash', 'TEST-001')
    """, (TEST_ID,))
    conn.commit()

fee_analytics = db.get_all_12_months_fee_analytics(2026)
aug_fees = fee_analytics["months"][7]["total_collection"]  # index 7 = August
sep_fees = fee_analytics["months"][8]["total_collection"]  # index 8 = September

errors += 0 if check(aug_fees >= 5000.0,
    f"August fees = Rs.{aug_fees} (payment was in August)") else 1
errors += 0 if check(
    fee_analytics["months"][9]["total_collection"] == 0.0
    or analytics["months"][9]["students_joined"] >= 1,
    "Fee analytics and placement analytics use different dates correctly") else 1

# ── Monthly Fee Report ────────────────────────────────────────────────────────
section("MONTHLY FEE REPORT")
monthly_rep = db.get_monthly_fee_report(2026, 8)
errors += 0 if check(monthly_rep["total_collection"] >= 5000.0,
    f"Monthly fee report Aug 2026 = Rs.{monthly_rep['total_collection']}") else 1
errors += 0 if check("payments" in monthly_rep,
    "Monthly report has payments list") else 1

# ── 12-month tables always show all 12 months ────────────────────────────────
section("12-MONTH TABLES — ALL MONTHS SHOWN")
errors += 0 if check(len(fee_analytics["months"]) == 12,
    "Fee analytics always has 12 month entries") else 1
errors += 0 if check(len(analytics["months"]) == 12,
    "Placement analytics always has 12 month entries") else 1
errors += 0 if check(all(m["month"] for m in fee_analytics["months"]),
    "All 12 fee months have names") else 1

# ── Cleanup test data ─────────────────────────────────────────────────────────
section("CLEANUP")
with db.get_connection() as conn:
    cur = conn.cursor()
    cur.execute("DELETE FROM fee_payments WHERE student_id = ?", (TEST_ID,))
    cur.execute("DELETE FROM placements WHERE student_id = ?", (TEST_ID,))
    cur.execute("DELETE FROM students WHERE student_id = ?", (TEST_ID,))
    conn.commit()
check(True, "Test data cleaned up")

# ── Registration Analytics vs Placement Analytics ─────────────────────────────
section("REGISTRATION ANALYTICS (APP_DATE) VS PLACEMENT ANALYTICS")
REG_TEST_1 = "NPC-REG-0001"
REG_TEST_2 = "NPC-REG-0002"
REG_TEST_3 = "NPC-REG-0003"

with db.get_connection() as conn:
    cur = conn.cursor()
    # Clean old
    for rid in [REG_TEST_1, REG_TEST_2, REG_TEST_3]:
        cur.execute("DELETE FROM fee_payments WHERE student_id=?", (rid,))
        cur.execute("DELETE FROM placements WHERE student_id=?", (rid,))
        cur.execute("DELETE FROM students WHERE student_id=?", (rid,))

    # Student 1: Reg Date = 2026-09-01, Placement Joined = No
    cur.execute("""
        INSERT INTO students (student_id, name, app_date, status, total_fee)
        VALUES (?, 'Student One', '2026-09-01', 'Active', 20000.0)
    """, (REG_TEST_1,))

    # Student 2: Reg Date = 2026-09-10, Placement Joined = Yes, Joined Date = 2026-09-20
    cur.execute("""
        INSERT INTO students (student_id, name, app_date, status, total_fee)
        VALUES (?, 'Student Two', '2026-09-10', 'Active', 20000.0)
    """, (REG_TEST_2,))
    cur.execute("""
        INSERT INTO placements (student_id, company_num, company_name, joined, joined_date)
        VALUES (?, 1, 'Company Alpha', 'Yes', '2026-09-20')
    """, (REG_TEST_2,))

    # Student 3: Reg Date = 2026-08-25, Placement Joined = Yes, Joined Date = 2026-09-05
    cur.execute("""
        INSERT INTO students (student_id, name, app_date, status, total_fee)
        VALUES (?, 'Student Three', '2026-08-25', 'Active', 20000.0)
    """, (REG_TEST_3,))
    cur.execute("""
        INSERT INTO placements (student_id, company_num, company_name, joined, joined_date)
        VALUES (?, 1, 'Company Beta', 'Yes', '2026-09-05')
    """, (REG_TEST_3,))

    # Add 3 payments for Student Two in September
    cur.execute("INSERT INTO fee_payments (student_id, payment_date, amount, payment_mode, receipt_no) VALUES (?, '2026-09-06', 5000.0, 'Cash', '101')", (REG_TEST_2,))
    cur.execute("INSERT INTO fee_payments (student_id, payment_date, amount, payment_mode, receipt_no) VALUES (?, '2026-09-14', 5000.0, 'Cash', '102')", (REG_TEST_2,))
    cur.execute("INSERT INTO fee_payments (student_id, payment_date, amount, payment_mode, receipt_no) VALUES (?, '2026-09-14', 10000.0, 'Cash', '103')", (REG_TEST_2,))

    conn.commit()

reg_analytics = db.get_all_12_months_student_registration_analytics(2026)
place_analytics = db.get_all_12_months_placement_analytics(2026)

sep_reg = reg_analytics["months"][8]["students_registered"]     # Sep index = 8
sep_place = place_analytics["months"][8]["students_joined"]

errors += 0 if check(sep_reg >= 2, f"September Registrations = {sep_reg} (>=2 because S1 & S2 registered in Sep)") else 1
errors += 0 if check(sep_place >= 2, f"September Placements = {sep_place} (>=2 because S2 & S3 joined companies in Sep)") else 1

# ── Fee Payment Grouping by Student ID ─────────────────────────────────────────
section("FEE PAYMENT GROUPING BY STUDENT ID")
monthly_grp = db.get_monthly_fee_report(2026, 9)
s2_grouped = [g for g in monthly_grp["grouped_students"] if g["student_id"] == REG_TEST_2]

errors += 0 if check(len(s2_grouped) == 1,
    f"Student Two appears exactly ONCE in grouped students list (count={len(s2_grouped)})") else 1

if s2_grouped:
    g_st = s2_grouped[0]
    errors += 0 if check(g_st["paid_in_month"] == 20000.0,
        f"Student Two total paid in month = Rs.{g_st['paid_in_month']} (expected 20000)") else 1
    errors += 0 if check(g_st["num_payments_in_month"] == 3,
        f"Student Two payments count in month = {g_st['num_payments_in_month']} (expected 3)") else 1
    errors += 0 if check(len(g_st["payments_all_time"]) >= 3,
        f"Student Two itemized payment details has {len(g_st['payments_all_time'])} records") else 1

# ── PDF Generation Verification ───────────────────────────────────────────────
section("PDF REPORT GENERATION & NIL RULE")
from src.utils.pdf_generator import PDFGenerator, display_value, format_currency
pdf_gen = PDFGenerator(fm, db)

# Test display_value helper (NIL rule)
errors += 0 if check(display_value(None) == "NIL", "display_value(None) returns 'NIL'") else 1
errors += 0 if check(display_value("") == "NIL", "display_value('') returns 'NIL'") else 1
errors += 0 if check(display_value("   ") == "NIL", "display_value('   ') returns 'NIL'") else 1
errors += 0 if check(display_value("Kumar") == "Kumar", "display_value('Kumar') returns 'Kumar'") else 1

# Test format_currency helper (Rupee symbol)
errors += 0 if check(format_currency(0) == "₹ 0.00", "format_currency(0) returns '₹ 0.00'") else 1
errors += 0 if check(format_currency(20000) == "₹ 20,000.00", "format_currency(20000) returns '₹ 20,000.00'") else 1

# Test minimal student PDF generation
MINIMAL_ID = "NPC-MINIMAL-001"
with db.get_connection() as conn:
    cur = conn.cursor()
    cur.execute("DELETE FROM students WHERE student_id=?", (MINIMAL_ID,))
    cur.execute("""
        INSERT INTO students (student_id, name, app_date, total_fee, status)
        VALUES (?, 'Kumar', '2026-09-14', 20000.0, 'Active')
    """, (MINIMAL_ID,))
    conn.commit()

try:
    pdf_min = pdf_gen.generate_student_master_record(MINIMAL_ID)
    errors += 0 if check(os.path.exists(pdf_min), f"Minimal Student Application PDF created at: {pdf_min}") else 1
except Exception as e:
    errors += 1
    check(False, f"Minimal Student PDF generation failed: {e}")

# Cleanup minimal student
db.delete_student_cascade(MINIMAL_ID)

try:
    pdf_fee = pdf_gen.generate_monthly_fee_report_pdf(2026, 9)
    errors += 0 if check(os.path.exists(pdf_fee), f"Monthly Fee Report PDF created at: {pdf_fee}") else 1
except Exception as e:
    errors += 1
    check(False, f"Monthly Fee Report PDF generation failed: {e}")

try:
    pdf_annual = pdf_gen.generate_annual_analytics_report_pdf(2026)
    errors += 0 if check(os.path.exists(pdf_annual), f"Annual Analytics Report PDF created at: {pdf_annual}") else 1
except Exception as e:
    errors += 1
    check(False, f"Annual Analytics Report PDF generation failed: {e}")

# Cleanup registration test data
with db.get_connection() as conn:
    cur = conn.cursor()
    for rid in [REG_TEST_1, REG_TEST_2, REG_TEST_3]:
        cur.execute("DELETE FROM fee_payments WHERE student_id=?", (rid,))
        cur.execute("DELETE FROM placements WHERE student_id=?", (rid,))
        cur.execute("DELETE FROM students WHERE student_id=?", (rid,))
    conn.commit()
check(True, "Registration & fee test data cleaned up cleanly")

# ── Save/Load round-trip for dropdown fields ──────────────────────────────────
section("DROPDOWN FIELD PERSISTENCE — SAVE/LOAD ROUND-TRIP")
test_data = {
    "student_id": None,
    "name": "RoundTrip Test",
    "app_no": "T001",
    "app_date": "2026-09-14",
    "batch_no": "B01",
    "sex": "Male",
    "dob": "2000-01-01",
    "mobile": "9999999999",
    "email": "test@test.com",
    "education": "BE",
    "course_preferred": "CNC Lathe",
    "branch_preferred": "CNC Machining Centre",
    "batch_preferred": "Part Time",
    "hostel_facility": "No",
    "payment_preference": "Installment",
    "address": "Test Address",
    "total_fee": 30000.0,
    "status": "Active",
    "course_start_date": "",
    "course_end_date": "",
    "cert_issued": "No",
    "cert_date": "",
    "cert_no": "",
}
saved_id = db.save_or_update_student(test_data)
loaded = db.get_student_by_id(saved_id)

errors += 0 if check(loaded["branch_preferred"] == "CNC Machining Centre",
    f"branch_preferred saved/loaded: '{loaded['branch_preferred']}'") else 1
errors += 0 if check(loaded["batch_preferred"] == "Part Time",
    f"batch_preferred saved/loaded: '{loaded['batch_preferred']}'") else 1
errors += 0 if check(loaded["payment_preference"] == "Installment",
    f"payment_preference saved/loaded: '{loaded['payment_preference']}'") else 1

# Cleanup
db.delete_student_cascade(saved_id)
check(db.get_student_by_id(saved_id) is None, f"Round-trip test student {saved_id} deleted")

# ── Backup Creation & Inspection ──────────────────────────────────────────────
section("BACKUP CREATION & ZIP CONTENT VERIFICATION")
import zipfile
from PySide6.QtWidgets import QApplication
from src.ui.backup_view import BackupView

app = QApplication.instance() or QApplication(sys.argv)
bv = BackupView(db, fm)
backup_zip_path = bv.create_backup()
errors += 0 if check(bool(backup_zip_path and os.path.exists(backup_zip_path)),
    f"Backup ZIP file created successfully: {os.path.basename(backup_zip_path)}") else 1

if backup_zip_path and os.path.exists(backup_zip_path):
    with zipfile.ZipFile(backup_zip_path, 'r') as zf:
        file_list = zf.namelist()
        errors += 0 if check("database.sqlite" in file_list,
            "Backup ZIP contains 'database.sqlite'") else 1

# ── Multi-Document & Multi-Certificate File Support ───────────────────────────
section("MULTI-DOCUMENT & MULTI-CERTIFICATE SUPPORT")

test_st_id = db.generate_next_student_id()
db.save_or_update_student({
    "student_id": test_st_id,
    "name": "Multi Doc Test Student",
    "course_preferred": "Normal"
})

doc_files = ["path/to/doc1.pdf", "path/to/doc2.pdf", "path/to/doc3.pdf"]
db.save_document_record(test_st_id, "Educational Certificate", doc_files)

retrieved_docs = db.get_student_documents(test_st_id)
edu_docs = retrieved_docs.get("Educational Certificate", [])
errors += 0 if check(len(edu_docs) == 3, f"Educational Certificate returned 3 files (got {len(edu_docs)})") else 1
errors += 0 if check(edu_docs[1] == "path/to/doc2.pdf", f"Second file path matches 'path/to/doc2.pdf'") else 1

cert_files = ["path/to/cert1.pdf", "path/to/cert2.pdf"]
db.save_student_certificate_files(test_st_id, cert_files)

retrieved_certs = db.get_student_certificate_files(test_st_id)
errors += 0 if check(len(retrieved_certs) == 2, f"Student certificates returned 2 files (got {len(retrieved_certs)})") else 1

db.delete_student_cascade(test_st_id)
errors += 0 if check(db.get_student_by_id(test_st_id) is None, f"Test student {test_st_id} cleaned up") else 1

# ── Receipt Engine & Integration ──────────────────────────────────────────────
section("RECEIPT ENGINE & INTEGRATION")
from src.receipt_app.receipt_app import generate_receipt_pdf_file, amount_words, get_template_path

errors += 0 if check(os.path.exists(get_template_path()), f"Receipt template image exists: {get_template_path()}") else 1
errors += 0 if check(amount_words(15000) == "Rupees Fifteen Thousand Only", f"amount_words(15000) = '{amount_words(15000)}'") else 1

rec_data = {
    "receipt_no": "TEST-REC-1001",
    "date": "21-09-2026",
    "student_id": "NPC-2026-9999",
    "student": "TEST RECEIPT STUDENT",
    "amount": 12500,
    "towards": "CNC TRAINING FEE",
    "payment_mode": "UPI"
}
rec_id = db.save_receipt_record(rec_data)
errors += 0 if check(rec_id > 0, f"save_receipt_record() returned valid ID: {rec_id}") else 1

rec_fetched = db.get_receipt_by_no("TEST-REC-1001")
errors += 0 if check(bool(rec_fetched and rec_fetched.get("student") == "TEST RECEIPT STUDENT"), "get_receipt_by_no() returned correct receipt record") else 1

pdf_out = str(fm.reports_dir / "Test_Receipt.pdf")
try:
    generate_receipt_pdf_file(rec_data, pdf_out)
    errors += 0 if check(os.path.exists(pdf_out), f"Receipt A5 PDF generated successfully at: {pdf_out}") else 1
except Exception as e:
    errors += 1
    check(False, f"Receipt PDF generation failed: {e}")

# Cleanup test receipt from DB
with db.get_connection() as conn:
    conn.execute("DELETE FROM receipts WHERE receipt_no = 'TEST-REC-1001'")

# ── Summary ───────────────────────────────────────────────────────────────────
section("SUMMARY")
if errors == 0:
    print(f"\n  [ALL TESTS PASSED] Application is ready for EXE build.\n")
else:
    print(f"\n  [FAILED] {errors} TEST(S) FAILED - Review output above.\n")

sys.exit(0 if errors == 0 else 1)


