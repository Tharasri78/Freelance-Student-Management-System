import os
import sys
import shutil
import subprocess
from pathlib import Path

def build_executable():
    project_dir = Path(__file__).resolve().parent
    dist_dir = project_dir / "dist"
    build_dir = project_dir / "build"
    
    print("=" * 60)
    print("BUILDING NEW PREMIER CNC STUDENT MANAGEMENT SYSTEM EXE")
    print("=" * 60)

    frontend_dir = project_dir / "frontend"
    print("Building React frontend...")
    frontend_build = subprocess.run(["npm", "run", "build"], cwd=str(frontend_dir), shell=True)
    if frontend_build.returncode != 0:
        print("Frontend build failed; stopping executable build.")
        return False

    # Clean old build/dist directories if they exist
    if dist_dir.exists():
        shutil.rmtree(dist_dir, ignore_errors=True)
    if build_dir.exists():
        shutil.rmtree(build_dir, ignore_errors=True)

    logo_path = project_dir / "assets" / "logo.png"
    if not logo_path.exists():
        print(f"Warning: Logo not found at {logo_path}")

    # PyInstaller Arguments using spec file
    cmd = [
        sys.executable,
        "-m", "PyInstaller",
        "--noconfirm",
        "--clean",
        str(project_dir / "NewPremierCNC_StudentManagement.spec")
    ]

    # Ensure NewPremierReceipt.exe is built and placed in src/receipt_app/
    receipt_exe_src = project_dir / "src" / "receipt_app" / "NewPremierReceipt.exe"
    if not receipt_exe_src.exists():
        print("Building standalone NewPremierReceipt.exe...")
        receipt_build_cmd = [
            sys.executable, "-m", "PyInstaller",
            "--noconfirm", "--clean", "--onefile", "--windowed",
            "--name=NewPremierReceipt",
            f"--add-data={project_dir / 'src' / 'receipt_app' / 'Receipt Final-Blue.png'};.",
            str(project_dir / "src" / "receipt_app" / "receipt_app.py")
        ]
        subprocess.run(receipt_build_cmd, cwd=str(project_dir))
        built_receipt = dist_dir / "NewPremierReceipt.exe"
        if built_receipt.exists():
            shutil.copy2(built_receipt, receipt_exe_src)

    print(f"Running PyInstaller command:\n{' '.join(cmd)}\n")
    result = subprocess.run(cmd, cwd=str(project_dir))

    if result.returncode == 0:
        exe_path = dist_dir / "NewPremierCNC_StudentManagement" / "NewPremierCNC_StudentManagement.exe"
        if exe_path.exists():
            internal_frontend = dist_dir / "NewPremierCNC_StudentManagement" / "_internal" / "frontend" / "index.html"
            if not internal_frontend.exists():
                print(f"Build finished but bundled frontend was not found at {internal_frontend}")
                return False
            
            # Copy NewPremierReceipt.exe directly to release directory
            if receipt_exe_src.exists():
                dest_receipt = dist_dir / "NewPremierCNC_StudentManagement" / "NewPremierReceipt.exe"
                shutil.copy2(receipt_exe_src, dest_receipt)
                print(f"Copied NewPremierReceipt.exe to release directory: {dest_receipt}")

            print("\n" + "=" * 60)
            print("BUILD SUCCESSFUL!")
            print(f"Executable created at:\n{exe_path}")
            print(f"Size: {exe_path.stat().st_size / (1024*1024):.2f} MB")
            print("=" * 60)
            return True
        else:
            print("Build command finished but EXE file was not found!")
            return False
    else:
        print(f"Build failed with exit code: {result.returncode}")
        return False

if __name__ == "__main__":
    success = build_executable()
    sys.exit(0 if success else 1)
