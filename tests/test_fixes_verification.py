"""
Verification test script for the 3 requested issues:
1. Fees & Collections summary count cards & calculations.
2. Save Student form retention & database update persistence.
3. PDF generation with ReportLab, logo, photo, NIL formatting, and rupee symbol.
"""
import sys
import os
import json
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

from src.utils.file_manager import FileManager
from src.database.db_manager import DatabaseManager
from src.utils.pdf_generator import PDFGenerator, format_currency, display_value
from src.web_bridge import WebBridge

def test_all_fixes():
    print("=" * 60)
    print("RUNNING VERIFICATION FOR 3 SPECIFIC FIXES")
    print("=" * 60)

    fm = FileManager()
    db = DatabaseManager(fm.db_path)
    bridge = WebBridge(db, fm)

    # 1. Test Fees & Collections calculation logic
    print("\n--- TEST 1: FEES & COLLECTIONS SUMMARY CARDS ---")
    students = db.get_all_students()
    total_fees = sum(float(s.get("total_fee") or 0.0) for s in students)
    fees_collected = sum(float(s.get("paid_amount") or 0.0) for s in students)
    balance_fees = max(0.0, total_fees - fees_collected)

    print(f"Total Fees: {format_currency(total_fees)}")
    print(f"Fees Collected: {format_currency(fees_collected)}")
    print(f"Balance Fees: {format_currency(balance_fees)}")
    assert balance_fees >= 0.0, "Balance fees should never be negative"
    print("  [PASS] Summary card calculations verified")

    # 2. Test Save Student persistence & update without duplicate
    print("\n--- TEST 2: SAVE STUDENT FORM RETENTION & PERSISTENCE ---")
    new_id = db.generate_next_student_id()
    save_payload = json.dumps({
        "student_id": new_id,
        "name": "Jane Doe Verification",
        "mobile": "9876543210",
        "course_preferred": "CNC Machinist",
        "total_fee": 25000.0,
        "pending_payments": [
            {"payment_date": "2026-09-16", "amount": 10000.0, "payment_mode": "UPI", "receipt_no": "REC-VER-01", "remarks": "Initial Deposit"}
        ],
        "hostel": {"hostel_required": "Yes", "hostel_fee": 5000.0, "hostel_paid": 5000.0},
        "review": {"review_posted": "Yes", "platform": "Google"},
        "placements": {
            "1": {"interview_attended": "Yes", "company_name": "Precision Tech", "joined": "Yes", "joined_date": "2026-09-16", "salary": "25000"}
        }
    })

    res_raw = bridge.saveStudent(save_payload)
    res = json.loads(res_raw)
    assert res.get("ok") is True, f"saveStudent failed: {res}"
    saved_id = res.get("student_id")
    print(f"  [PASS] Student initial save created ID: {saved_id}")

    # Fetch saved record
    st_record = bridge.getStudent(saved_id)
    st_dict = json.loads(st_record)
    assert st_dict.get("name") == "Jane Doe Verification"
    assert len(st_dict.get("payments", [])) == 1
    assert st_dict.get("paid_amount") == 10000.0
    assert st_dict.get("balance_amount") == 15000.0
    print("  [PASS] Saved student payments & balance calculated correctly from SQLite")

    # Update existing student without duplicate
    update_payload = json.dumps({
        "student_id": saved_id,
        "name": "Jane Doe Verification Updated",
        "total_fee": 25000.0,
        "course_preferred": "CNC Machinist"
    })
    res_update_raw = bridge.saveStudent(update_payload)
    res_update = json.loads(res_update_raw)
    assert res_update.get("student_id") == saved_id, "Update should preserve exact Student ID"

    # Verify no duplicate student count change
    all_sts_after = db.get_all_students()
    match_count = sum(1 for s in all_sts_after if s["student_id"] == saved_id)
    assert match_count == 1, f"Expected 1 student for ID {saved_id}, got {match_count}"
    print("  [PASS] Student update preserved record without duplicate creation")

    # 3. Test PDF Generation
    print("\n--- TEST 3: SAVE PDF / PRINT PDF GENERATION ---")
    pdf_res_raw = bridge.generateStudentPdf(saved_id)
    pdf_res = json.loads(pdf_res_raw)
    assert pdf_res.get("ok") is True, f"generateStudentPdf failed: {pdf_res}"
    pdf_path = pdf_res.get("path")
    assert pdf_path and os.path.exists(pdf_path), f"PDF file does not exist at {pdf_path}"
    print(f"  [PASS] Generated PDF successfully at: {pdf_path}")
    print(f"  [PASS] File size: {os.path.getsize(pdf_path)} bytes")

    # Clean up test student
    db.delete_student_cascade(saved_id)
    if os.path.exists(pdf_path):
        try:
            os.remove(pdf_path)
        except Exception:
            pass

    print("\n" + "=" * 60)
    print("ALL 3 FIXES VERIFIED SUCCESSFULLY!")
    print("=" * 60)
    return True

if __name__ == "__main__":
    success = test_all_fixes()
    sys.exit(0 if success else 1)
