import os
import shutil
import zipfile
from pathlib import Path
import datetime

def create_release_zip():
    project_dir = Path(__file__).resolve().parent
    dist_dir = project_dir / "dist" / "NewPremierCNC_StudentManagement"
    exe_path = dist_dir / "NewPremierCNC_StudentManagement.exe"
    
    if not exe_path.exists():
        print(f"ERROR: EXE not found at {exe_path}")
        return False

    zip_name = "NewPremierCNC_StudentManagement_Release.zip"
    zip_path = project_dir / zip_name

    print(f"Creating release ZIP: {zip_path}")

    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        # 1. Add the entire dist folder (EXE + DLLs + Qt libs)
        for f in dist_dir.rglob("*"):
            if f.is_file():
                arcname = f.relative_to(project_dir)
                zf.write(f, arcname)
                print(f"  Added: {arcname}")

        # 2. Add source files
        for src_file in [
            "main.py",
            "build_app.py",
            "requirements.txt",
            "README.md",
            "NewPremierCNC_StudentManagement.spec",
        ]:
            fp = project_dir / src_file
            if fp.exists():
                zf.write(fp, src_file)
                print(f"  Added: {src_file}")

        # 3. Add entire src/ directory
        for f in (project_dir / "src").rglob("*"):
            if f.is_file() and "__pycache__" not in str(f):
                arcname = f.relative_to(project_dir)
                zf.write(f, arcname)
                print(f"  Added: {arcname}")

        # 4. Add assets/
        for f in (project_dir / "assets").rglob("*"):
            if f.is_file():
                arcname = f.relative_to(project_dir)
                zf.write(f, arcname)
                print(f"  Added: {arcname}")

        # 5. Add StudentData structure documentation
        doc_content = """STUDENT DATA DIRECTORY STRUCTURE
=====================================
The application stores all persistent data at:
  %LOCALAPPDATA%\\NewPremierCNC\\StudentData\\

Subdirectories created automatically on first launch:
  database.sqlite    - Main SQLite database
  photos/            - Student passport photos
  documents/         - Student uploaded documents  
  certificates/      - Certificate copies
  agreements/        - Company placement agreements
  backups/           - Manual/automatic database backups
  reports/           - Generated PDF reports

BACKUP LOCATION (Windows):
  C:\\Users\\<YourUsername>\\AppData\\Local\\NewPremierCNC\\StudentData\\

INSTALLATION:
  No installation required. Run NewPremierCNC_StudentManagement.exe directly.
  All data is saved automatically and persists between sessions.
"""
        zf.writestr("STUDENTDATA_STRUCTURE.txt", doc_content)
        print("  Added: STUDENTDATA_STRUCTURE.txt")

    zip_size_mb = zip_path.stat().st_size / 1024 / 1024
    print(f"\n{'='*60}")
    print(f"RELEASE ZIP CREATED SUCCESSFULLY!")
    print(f"File: {zip_path}")
    print(f"Size: {zip_size_mb:.2f} MB")
    print(f"\nContents summary:")
    with zipfile.ZipFile(zip_path, "r") as zf:
        names = zf.namelist()
        print(f"  Total files in ZIP: {len(names)}")
        # Show key files
        key_files = [n for n in names if n.endswith(".exe") or n in [
            "main.py", "build_app.py", "requirements.txt", "README.md",
            "assets/logo.png", "STUDENTDATA_STRUCTURE.txt"
        ]]
        print(f"\n  Key files:")
        for kf in key_files:
            info = zf.getinfo(kf)
            print(f"    {kf}  ({info.file_size/1024:.1f} KB)")
    print(f"{'='*60}")
    return True

if __name__ == "__main__":
    create_release_zip()
