#  Freelance Project – Student Management System

A professional, offline Windows desktop application developed for **NEW PREMIER CNC TRAINING CENTRE, Coimbatore**, as a **Freelance Client Project** to simplify student administration and institute operations.

<p align="left">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/PySide6-41CD52?style=for-the-badge&logo=qt&logoColor=white" />
  <img src="https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white" />
  <img src="https://img.shields.io/badge/Platform-Windows-0078D6?style=for-the-badge&logo=windows&logoColor=white" />
  <img src="https://img.shields.io/badge/Mode-Offline-2EA44F?style=for-the-badge" />
</p>

---

## 📌 Overview

A centralized student management solution designed to handle the institute's daily administrative activities. It provides student records, fee tracking, document management, training, certificates, and placement tracking through a desktop interface.

## ✨ Key Features

| Module | Features |
|---|---|
| 📊 Dashboard | Statistics and centralized navigation |
| 👨‍🎓 Student Management | Registration, profiles, student IDs, photos and documents |
| 💰 Fee Management | Fee tracking, payment entries and transaction history |
| 🏠 Hostel Management | Hostel-related student records |
| 📁 Document Management | Upload and organize student documents |
| 🎓 Training & Certificates | Training records and certificate management |
| ⭐ Course Reviews | Student course review records |
| 💼 Interview & Placement | Company-wise interview and placement history |
| 📈 Reports & Analytics | Student, fee and placement reports |
| 🖨️ PDF & Printing | A4 PDF generation and Windows printing |
| 🔄 Backup & Restore | ZIP backup and data restoration |

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| 🐍 Python | Core application development |
| 🖥️ PySide6 (Qt6) | Desktop user interface |
| 🗄️ SQLite | Local database |
| 📄 ReportLab | PDF generation |
| 📦 PyInstaller | Windows executable packaging |
| ⚛️ React | Frontend |
| 📘 TypeScript | Frontend development |
| ⚡ Vite | Frontend build tooling |

## 💾 Offline Data Storage

Application data is stored locally:

```text
%LOCALAPPDATA%\NewPremierCNC\StudentData
```

```text
StudentData/
├── database.sqlite
├── photos/
├── documents/
├── certificates/
├── agreements/
├── backups/
└── reports/
```

- No internet connection required for normal application operation.
- Student records are stored in a local SQLite database.
- Uploaded files are maintained in dedicated directories.
- Backup and restore functionality supports data recovery.

## 🗂️ Project Structure

```text
NewPremierCNC_StudentManagement/
│
├── assets/
│   └── logo.png
├── docs/
├── frontend/
├── src/
│   ├── database/
│   ├── ui/
│   └── utils/
├── tests/
├── main.py
├── build_app.py
├── requirements.txt
└── README.md
```

## 🚀 Installation & Setup

### Prerequisites

- Windows 10 or later
- Python 3.10+
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/Tharasri78/Freelance-Student-Management-System.git
```

### 2. Open the Project Directory

```bash
cd Freelance-Student-Management-System
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Application

```bash
python main.py
```

## 📦 Build Windows Executable

Generate a standalone Windows application using PyInstaller:

```bash
python build_app.py
```

The generated executable will be available in the build output directory.

## 📋 Project Information

| Property | Details |
|---|---|
| Client | NEW PREMIER CNC TRAINING CENTRE |
| Location | Coimbatore, Tamil Nadu |
| Project Category | Freelance Client Project |
| Application | Student Management System |
| Platform | Windows Desktop |
| Database | SQLite |
| Operation | Offline / Local Storage |
| Packaging | PyInstaller |

---

<p align="center">
  <b>Built with Python and PySide6</b><br/>
  Student Management System · NEW PREMIER CNC TRAINING CENTRE
</p>