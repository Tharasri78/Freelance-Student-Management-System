"""
Create a source-based client distribution ZIP for New Premier CNC Student Management System.

This script creates NewPremierCNC_StudentManagement_Source.zip containing only
the source files needed to build the application on another computer.

Excluded from ZIP:
  - dist/ (prebuilt EXEs)
  - build/ (PyInstaller build artifacts)
  - node_modules/ (npm packages - client installs their own)
  - frontend/dist/ (React build output - client builds their own)
  - __pycache__/ (Python bytecode cache)
  - .venv/ / .venv-win/ (virtual environments)
  - .uv-cache/ / .uv-python/ (uv tool cache)
  - *.pyc (compiled Python)
  - src/receipt_app/dist/ (receipt build output)
  - src/receipt_app/build/ (receipt build artifacts)
  - src/receipt_app/NewPremierReceipt.exe (prebuilt EXE)
  - src/receipt_app/__pycache__/ (bytecode)
  - NewPremierCNC_StudentManagement_Client/ (old client folder)
  - NewPremierCNC_StudentManagement_Client*.zip (old client zip)
  - NewPremierCNC_StudentManagement_Release.zip (old release zip)
  - New_Premier_Receipt_Blue_A5_FIXED_V2.zip (old receipt zip)
  - scratch/ (development scratch files)
  - tests/ (test files - optional for client)
  - *.db (database files)
  - crash_log.txt
  - system-test-*.txt
  - tsconfig.tsbuildinfo (generated file)
  - src/receipt_app_backup_old/ (old backup)
  - src/FINAL FINAL New_Premier_Receipt_Blue_A5_SAMPLE_MATCH_V7/ (dev folder)
  - create_release_zip.py (internal dev script)
  - create_source_zip.py (this script itself)
"""

import os
import zipfile
import shutil
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
OUTPUT_ZIP_NAME = "NewPremierCNC_StudentManagement_Source.zip"
OUTPUT_ZIP_PATH = PROJECT_ROOT / OUTPUT_ZIP_NAME
ZIP_INNER_FOLDER = "NewPremierCNC_StudentManagement_Source"

# ============================================================
# Rules: directories to completely exclude (by name anywhere in path)
# ============================================================
EXCLUDE_DIR_NAMES = {
    "dist",
    "build",
    "node_modules",
    "__pycache__",
    ".venv",
    ".venv-win",
    ".uv-cache",
    ".uv-python",
    "scratch",
    "tests",
    "receipt_app_backup_old",
    "FINAL FINAL New_Premier_Receipt_Blue_A5_SAMPLE_MATCH_V7",
    "NewPremierCNC_StudentManagement_Client",
}

# ============================================================
# Rules: specific file names to exclude (exact match, case-insensitive)
# ============================================================
EXCLUDE_FILE_NAMES = {
    "newpremiercnc_studentmanagement_client.zip",
    "newpremiercnc_studentmanagement_client (2).zip",
    "newpremiercnc_studentmanagement_release.zip",
    "new_premier_receipt_blue_a5_fixed_v2.zip",
    "newpremierreceipt.exe",
    "crash_log.txt",
    "system-test-current.txt",
    "system-test-final.txt",
    "system-test-final-restored.txt",
    "system-test-parity.txt",
    "tsconfig.tsbuildinfo",
    "create_release_zip.py",
    "create_source_zip.py",
}

# ============================================================
# Rules: file extensions to exclude
# ============================================================
EXCLUDE_EXTENSIONS = {
    ".pyc",
    ".pyo",
    ".db",
    ".sqlite",
    ".sqlite3",
}


def should_exclude_path(rel_path: Path) -> bool:
    """Return True if this path should be excluded from the ZIP."""
    parts = rel_path.parts

    # Check each part for excluded directory names
    for part in parts[:-1]:  # All parts except last (filename)
        if part in EXCLUDE_DIR_NAMES:
            return True
        # Handle case-insensitive match
        if part.lower() in {d.lower() for d in EXCLUDE_DIR_NAMES}:
            return True

    # Check the file itself
    filename = parts[-1]
    filename_lower = filename.lower()

    if filename_lower in EXCLUDE_FILE_NAMES:
        return True

    ext = Path(filename).suffix.lower()
    if ext in EXCLUDE_EXTENSIONS:
        return True

    return False


def create_source_zip():
    print("=" * 60)
    print("  NEW PREMIER CNC - Source Distribution ZIP Creator")
    print("=" * 60)
    print()
    print(f"Project Root : {PROJECT_ROOT}")
    print(f"Output ZIP   : {OUTPUT_ZIP_PATH}")
    print()

    # Remove existing output ZIP if present
    if OUTPUT_ZIP_PATH.exists():
        print(f"[INFO] Removing existing ZIP: {OUTPUT_ZIP_NAME}")
        OUTPUT_ZIP_PATH.unlink()

    included_files = []
    excluded_files = []

    with zipfile.ZipFile(OUTPUT_ZIP_PATH, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        for abs_path in sorted(PROJECT_ROOT.rglob("*")):
            if not abs_path.is_file():
                continue

            rel_path = abs_path.relative_to(PROJECT_ROOT)

            # Skip the output zip itself
            if abs_path == OUTPUT_ZIP_PATH:
                continue

            if should_exclude_path(rel_path):
                excluded_files.append(str(rel_path))
                continue

            # Add to ZIP under inner folder name
            arcname = Path(ZIP_INNER_FOLDER) / rel_path
            zf.write(abs_path, arcname)
            included_files.append(str(rel_path))

    print(f"[OK] Included {len(included_files)} files in ZIP")
    print()
    print("Sample of included files:")
    for f in included_files[:30]:
        print(f"  + {f}")
    if len(included_files) > 30:
        print(f"  ... and {len(included_files) - 30} more files")

    print()
    print(f"[INFO] Excluded {len(excluded_files)} files/paths")
    print()

    zip_size_mb = OUTPUT_ZIP_PATH.stat().st_size / (1024 * 1024)
    print(f"[OK] ZIP created: {OUTPUT_ZIP_NAME}")
    print(f"     Size: {zip_size_mb:.1f} MB")
    print()
    print("=" * 60)
    print("  DONE! Send this ZIP to the client.")
    print("=" * 60)
    print()
    print("Client instructions:")
    print("  1. Extract the ZIP")
    print("  2. Open CMD in the extracted folder")
    print("  3. Run: INSTALL_AND_BUILD.bat")


if __name__ == "__main__":
    create_source_zip()
