import os
import sys
from pathlib import Path

project_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_dir))

from src.utils.file_manager import FileManager
from src.database.db_manager import DatabaseManager
from src.web_bridge import WebBridge

def test_launch_fix():
    print("=" * 60)
    print("TESTING RECEIPT APP LAUNCH PATH RESOLUTION")
    print("=" * 60)

    fm = FileManager()
    db = DatabaseManager(fm.db_path)
    wb = WebBridge(db, fm)

    # Test path resolution
    exe_path = wb._get_receipt_exe_path()
    print(f"Resolved Receipt EXE path: {exe_path}")
    assert exe_path is not None, "Failed to resolve Receipt App path!"
    assert exe_path.exists(), f"Path {exe_path} does not exist!"
    assert exe_path.name.lower() == "newpremierreceipt.exe", f"Path must be NewPremierReceipt.exe, got: {exe_path.name}"
    print("  [OK] Resolved exact standalone Receipt EXE: NewPremierReceipt.exe")

    # Verify release directory contains NewPremierReceipt.exe
    dist_receipt = project_dir / "dist" / "NewPremierCNC_StudentManagement" / "NewPremierReceipt.exe"
    print(f"Dist release Receipt EXE: {dist_receipt}")
    assert dist_receipt.exists(), f"NewPremierReceipt.exe missing from release folder {dist_receipt}"
    print("  [OK] NewPremierReceipt.exe verified inside release bundle directory.")

    print("\n" + "=" * 60)
    print("RECEIPT APP LAUNCH FIX VERIFIED SUCCESSFULLY!")
    print("=" * 60)
    return True

if __name__ == "__main__":
    success = test_launch_fix()
    sys.exit(0 if success else 1)
