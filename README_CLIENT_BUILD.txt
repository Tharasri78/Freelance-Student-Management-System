============================================================
  NEW PREMIER CNC STUDENT MANAGEMENT SYSTEM
  Client Build Instructions
============================================================

OVERVIEW
--------
This package contains the COMPLETE SOURCE CODE for the
New Premier CNC Student Management System.

You must build the application on your own computer by running
the provided INSTALL_AND_BUILD.bat script.

DO NOT double-click the .bat file from File Explorer.
You must run it from the Command Prompt (CMD).


============================================================
REQUIREMENTS - BEFORE YOU START
============================================================

You need the following software installed on your Windows PC:

1. Python 3.11 or later
   Download: https://www.python.org/downloads/
   
   IMPORTANT: During installation, tick:
     [x] Add Python to PATH

2. Node.js 18 LTS or later
   Download: https://nodejs.org/en/download/
   (Choose the "LTS" (Long Term Support) version for Windows)

3. Internet connection
   (Required to download Python and Node.js packages during build)

4. At least 3 GB of free disk space
   (PyInstaller creates large bundles)


============================================================
BUILD INSTRUCTIONS - STEP BY STEP
============================================================

Step 1: Extract the ZIP
-----------------------
Extract the ZIP file to a location of your choice.
Example: C:\NewPremierCNC_Build\

IMPORTANT:
- Avoid paths with spaces or special characters.
- Do NOT extract inside a OneDrive, Dropbox, or synced folder.
  (This can cause permission errors during build.)

Step 2: Open Command Prompt (CMD)
----------------------------------
Press the Windows key, type "cmd", then press Enter.

Step 3: Navigate to the extracted folder
-----------------------------------------
Type the following command (replace with your actual path):

  cd C:\NewPremierCNC_Build\NewPremierCNC_StudentManagement_Source

Press Enter.

Step 4: Run the build script
------------------------------
Type:

  INSTALL_AND_BUILD.bat

Press Enter.

The script will automatically:
  - Verify Python and Node.js are installed
  - Install all required Python packages
  - Install all required Node.js packages
  - Build the React frontend
  - Build the Student Management EXE
  - Build the standalone Receipt EXE
  - Assemble the final dist folder

Step 5: Wait for the build to complete
-----------------------------------------
The build typically takes 5 to 15 minutes depending on
your internet speed and computer speed.

Do NOT close the CMD window while building.

Step 6: Run the application
-----------------------------
After a successful build, your application will be in:

  dist\NewPremierCNC_StudentManagement\

Open that folder and double-click:

  NewPremierCNC_StudentManagement.exe

The standalone Receipt App is also in that folder as:

  NewPremierReceipt.exe


============================================================
TROUBLESHOOTING
============================================================

Problem: "Python is NOT found in PATH"
Solution:
  Reinstall Python from https://www.python.org/downloads/
  On the first installer screen, tick: [x] Add Python to PATH
  Then open a new CMD window and try again.

Problem: "Node.js is NOT found in PATH"
Solution:
  Install Node.js LTS from https://nodejs.org/
  After installation, open a NEW CMD window and try again.

Problem: pip install fails / network error
Solution:
  Check your internet connection.
  If behind a proxy, contact your IT department.

Problem: PyInstaller fails with "module not found"
Solution:
  Run this command manually:
    pip install PySide6 PySide6-Addons PySide6-Essentials reportlab Pillow pyinstaller
  Then re-run INSTALL_AND_BUILD.bat

Problem: EXE opens but shows a blank/white screen
Solution:
  The React frontend may not have built correctly.
  Delete the frontend\dist folder if it exists and re-run the script.

Problem: "Access is denied" errors
Solution:
  Run CMD as Administrator:
    Right-click CMD → "Run as administrator"
  Or move the project folder out of OneDrive/Desktop.


============================================================
DATA STORAGE
============================================================

The application stores all student and receipt data in:

  %LOCALAPPDATA%\NewPremierCNC\StudentData\

This is typically:
  C:\Users\<YourName>\AppData\Local\NewPremierCNC\StudentData\

The database (students.db) is NOT included in this package.
A fresh empty database will be created automatically on
first launch.


============================================================
CONTACT
============================================================

If you experience issues that cannot be resolved with the
troubleshooting steps above, contact your system supplier
with the contents of the CMD window (take a screenshot).

============================================================
