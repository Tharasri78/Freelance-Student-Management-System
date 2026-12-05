import os
import sys
import json
import sqlite3
from pathlib import Path

project_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_dir))

from src.utils.file_manager import FileManager
from src.database.db_manager import DatabaseManager
from src.receipt_app.receipt_app import get_template_path, amount_words, generate_receipt_pdf_file

def verify_receipt_integration():
    print("=" * 60)
    print("VERIFYING RECEIPT INTEGRATION & STANDALONE ASSETS")
    print("=" * 60)

    # 1. Verify ZIP extraction and template asset
    template_p = get_template_path()
    print(f"1. Template path: {template_p}")
    assert template_p.exists(), "Receipt Final-Blue.png does not exist!"
    print("   [OK] Receipt Final-Blue.png artwork template exists.")

    # 2. Verify dist bundle assets
    dist_template = project_dir / "dist" / "NewPremierCNC_StudentManagement" / "_internal" / "src" / "receipt_app" / "Receipt Final-Blue.png"
    if not dist_template.exists():
        dist_template = project_dir / "dist" / "NewPremierCNC_StudentManagement" / "_internal" / "Receipt Final-Blue.png"
    print(f"2. Bundled dist template: {dist_template}")
    assert dist_template.exists(), f"Bundled dist template missing at {dist_template}"
    print("   [OK] Bundled dist template exists in compiled EXE release folder.")

    # 3. Verify amount_words calculation
    words = amount_words(25500)
    print(f"3. Amount words test: 25500 -> '{words}'")
    assert words == "Rupees Twenty Five Thousand Five Hundred Only"
    print("   [OK] amount_words calculation verified.")

    # 4. Verify DB table and schema
    fm = FileManager()
    db = DatabaseManager(fm.db_path)
    
    rec_payload = {
        "receipt_no": "VERIFY-REC-2026",
        "date": "21-09-2026",
        "student_id": "NPC-2026-0001",
        "student": "VERIFICATION STUDENT NAME",
        "amount": 15000.0,
        "amount_words": "Rupees Fifteen Thousand Only",
        "towards": "CNC TRAINING FEE",
        "payment_mode": "CASH"
    }

    rec_id = db.save_receipt_record(rec_payload)
    print(f"4. Saved receipt ID: {rec_id}")
    assert rec_id > 0, "Failed to save receipt record to database!"

    rec_row = db.get_receipt_by_id(rec_id)
    assert rec_row is not None and rec_row["student_id"] == "NPC-2026-0001"
    print("   [OK] Receipt record successfully persisted and retrieved from SQLite DB.")

    # 5. Verify A5 PDF generation
    pdf_out = str(fm.reports_dir / "Verification_Receipt_A5.pdf")
    pdf_res = generate_receipt_pdf_file(rec_payload, pdf_out)
    assert os.path.exists(pdf_res), f"PDF file not generated at {pdf_res}"
    print(f"5. A5 PDF generated successfully: {pdf_res}")
    print("   [OK] ReportLab A5 Landscape receipt PDF generation verified.")

    # 6. Cleanup test receipt
    with db.get_connection() as conn:
        conn.execute("DELETE FROM receipts WHERE receipt_no = 'VERIFY-REC-2026'")
    print("6. Cleaned up verification test data.")

    print("\n" + "=" * 60)
    print("ALL RECEIPT INTEGRATION VERIFICATIONS PASSED SUCCESSFULLY!")
    print("=" * 60)
    return True

if __name__ == "__main__":
    success = verify_receipt_integration()
    sys.exit(0 if success else 1)
