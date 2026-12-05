import os
import sys
import time
import subprocess
from pathlib import Path

# Add project root to sys.path
project_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_dir))

from src.utils.file_manager import get_app_data_dir
from src.database.db_manager import DatabaseManager

def test_executable_lifecycle():
    exe_path = project_dir / "dist" / "NewPremierCNC_StudentManagement" / "NewPremierCNC_StudentManagement.exe"
    
    print("=" * 60)
    print("TESTING COMPILED WINDOWS EXECUTABLE")
    print(f"Target EXE: {exe_path}")
    print("=" * 60)

    if not exe_path.exists():
        print(f"Error: Executable not found at {exe_path}")
        return False

    app_data_dir = get_app_data_dir()
    db_path = app_data_dir / "database.sqlite"

    print(f"1. Target Data Folder: {app_data_dir}")
    
    # Launch EXE process for 5 seconds to verify no instant DLL / startup crash
    print("2. Spawning process to verify startup...")
    proc = subprocess.Popen([str(exe_path)])
    
    # Wait 4 seconds for window & database initialization
    time.sleep(4)
    
    # Check if process crashed early
    poll = proc.poll()
    if poll is not None and poll != 0:
        print(f"Error: EXE crashed prematurely with returncode {poll}")
        return False

    print("3. Terminating process safely...")
    proc.terminate()
    try:
        proc.wait(timeout=3)
    except subprocess.TimeoutExpired:
        proc.kill()

    # Verify data folder auto-creation
    print("4. Verifying StudentData auto-created folders...")
    required_folders = ["photos", "documents", "certificates", "agreements", "backups", "reports"]
    for folder in required_folders:
        f_path = app_data_dir / folder
        if not f_path.exists():
            print(f"Error: Required subfolder {folder} was not created!")
            return False
        print(f"  [OK] {folder}/ exists")

    if not db_path.exists():
        print("Error: database.sqlite was not initialized by EXE startup!")
        return False
    print("  [OK] database.sqlite initialized")

    # Insert test student record into SQLite DB to simulate user session
    print("5. Writing test record to database...")
    db = DatabaseManager(db_path)
    st_id = db.save_or_update_student({
        "name": "EXE Persistence Test Student",
        "total_fee": 30000.0,
        "course_preferred": "CNC Machinist"
    })
    db.add_fee_payment(st_id, "2026-09-14", 10000.0, "UPI", "EXE-REC-001", "Test session 1 payment")

    # Re-launch EXE to verify persistence across restarts
    print("6. Re-launching EXE to test persistence across closing & reopening...")
    proc2 = subprocess.Popen([str(exe_path)])
    time.sleep(4)
    proc2.terminate()
    try:
        proc2.wait(timeout=3)
    except subprocess.TimeoutExpired:
        proc2.kill()

    # Re-check database records
    db2 = DatabaseManager(db_path)
    st = db2.get_student_by_id(st_id)
    if not st or st["name"] != "EXE Persistence Test Student":
        print("Error: Student record failed persistence test!")
        return False
    
    if st["paid_amount"] != 10000.0 or st["balance_amount"] != 20000.0:
        print("Error: Payment persistence check failed!")
        return False

    print("\n" + "=" * 60)
    print("ALL EXE TESTS PASSED SUCCESSFULLY!")
    print(f"Verified Student ID: {st_id}")
    print(f"Verified Balance: INR {st['balance_amount']:,.2f}")
    print("=" * 60)
    return True

if __name__ == "__main__":
    success = test_executable_lifecycle()
    sys.exit(0 if success else 1)
