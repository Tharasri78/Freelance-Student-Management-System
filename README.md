# NEW PREMIER CNC TRAINING CENTRE - Student Management System

Professional, offline Windows Desktop Student Management Application developed for:

**NEW PREMIER CNC TRAINING CENTRE**  
19-A, Rathina Sabapathy Street, Saibaba Colony, Coimbatore - 641 038  
Phone: 99424 33200 / 98432 33403  
Email: newpremiertc@gmail.com | Website: www.newpremiercnc.com  
*Training since 2005*

---

## 🌟 Key Application Features

1. **Modern Professional Interface**:
   - Built with PySide6 (Qt6) in a curated dark blue/cyan palette (`#1A365D`, `#2B6CB0`).
   - Clean sidebar navigation, stat cards, dynamic search, tabbed student profile editor.
   - Genuine high-resolution Institute logo image integrated across GUI header, sidebar, and PDF reports.

2. **Offline Data Persistence (%LOCALAPPDATA%\NewPremierCNC\StudentData)**:
   - Zero internet or web server requirement. Runs 100% offline.
   - Auto-creates data directories:
     - `database.sqlite`
     - `photos/`
     - `documents/`
     - `certificates/`
     - `agreements/`
     - `backups/`
     - `reports/`

3. **Student ID Formatting**:
   - Unique formatted IDs generated automatically: `NPC-2026-0001`, `NPC-2026-0002`, etc.

4. **Non-Mandatory Registration Forms**:
   - No required fields for saving! Form saves cleanly even if only Name or partial data is entered.
   - Numeric-only 10-digit mobile field validation.
   - Date pickers with calendar popups, DOB constrained to prevent future dates.
   - Form state preserved when uploading files, switching tabs, or opening pickers.

5. **Fees & Collections**:
   - Auto-calculates `Balance = Total Fees - Paid Amount`.
   - Fee payment history table with transaction modes (Cash, UPI, Bank Transfer, Card, Other).
   - Instant capture of fee payments entered prior to saving.

6. **Placement History (Company 1, 2, 3)**:
   - Tracks up to 3 company interview & placement records per student without overwriting history.
   - Monthly placement analytics filtered strictly by **Company Joined Date**.

7. **A4 PDF Reports & Windows Printing**:
   - ReportLab PDF generator incorporating institute logo, contact details, student photo, formatted tables, and unicode Rupee symbol `₹`.
   - Windows direct printing integration.

8. **Full System ZIP Backup & Restore**:
   - Compresses database, student photos, certificates, agreements, and uploaded documents into a timestamped zip archive for disaster recovery.

---

## 📁 Executable & Project Structure

```
NewPremierCNC_StudentManagement/
├── dist/
│   └── NewPremierCNC_StudentManagement/
│       └── NewPremierCNC_StudentManagement.exe   # Standalone Windows Executable
├── assets/
│   └── logo.png                                 # Institute Logo
├── src/
│   ├── database/                                # SQLite DB Manager & Models
│   ├── ui/                                      # PySide6 Views & QSS Styles
│   └── utils/                                   # File Manager, PDF Gen, Printer
├── tests/                                       # Unit and EXE Integration Tests
├── main.py                                      # Source Entry Point
├── build_app.py                                 # Automated PyInstaller Build Script
├── requirements.txt                             # Python Dependencies
└── README.md                                    # Documentation
```

---

## 🚀 How to Run the Application

### Option A: Running Standalone Executable (No Python Required)
Double-click:
`dist\NewPremierCNC_StudentManagement\NewPremierCNC_StudentManagement.exe`

### Option B: Running from Source Code
1. Install Python 3.10+
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Launch application:
   ```bash
   python main.py
   ```
