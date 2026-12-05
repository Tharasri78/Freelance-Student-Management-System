# React Desktop Frontend Migration Plan

## Decision

Use a bundled React + TypeScript + Tailwind frontend hosted inside the existing PySide6 desktop process with `QWebEngineView` and `QWebChannel`.

This is a better fit than Electron for this application because it keeps one Windows executable, preserves the existing Python services and local data path, and does not require a browser, Node.js, Python process, or development server after installation.

## Ownership Boundaries

- React/TypeScript owns navigation, layout, responsive components, tables, file lists, dialogs, form presentation, and client-side view state.
- Python remains the only owner of business rules, SQLite reads/writes, fee calculations, PDF generation, printing, file copying, and backup/restore.
- SQLite remains at `%LOCALAPPDATA%\\NewPremierCNC\\StudentData\\database.sqlite`.
- Existing uploaded files remain under the current `documents`, `certificates`, `photos`, `agreements`, and `backups` directories.

## Communication

The host exposes one typed JSON RPC bridge through `QWebChannel`. React calls methods such as `listStudents`, `getStudent`, `saveStudent`, `listDocuments`, `uploadDocument`, `replaceDocument`, `removeDocument`, `listCertificates`, `uploadCertificate`, `replaceCertificate`, `removeCertificate`, `getReports`, `createBackup`, and `restoreBackup`.

The bridge delegates to `DatabaseManager`, `FileManager`, `PDFGenerator`, printer helpers, and the existing backup implementation. React never opens SQLite and never reimplements calculations.

## Frontend Structure

- `frontend/`: Vite React TypeScript application.
- `frontend/src/components/`: scoped reusable UI primitives and file-list components.
- `frontend/src/features/`: directory, student profile, documents, certificates, fees, placement, reports, settings, and backup screens.
- `frontend/src/lib/bridge.ts`: typed host bridge client with a browser-development fallback.
- `frontend/dist/`: production assets copied into the PyInstaller bundle.

The file-list component is shared by Documents and Certificates, but its styles are scoped to React components and cannot alter the Student Profile action bar.

## Packaging Workflow

1. `npm run build` creates static frontend assets.
2. `build_app.py` runs that build, then packages `frontend/dist` and the Python host with PyInstaller.
3. The user launches one `NewPremierCNC_StudentManagement.exe`.
4. The host loads the bundled `index.html`; persistent data continues using the existing local application directory.

## Migration Stages

1. Add the typed bridge and React shell without changing database schema or business logic.
2. Migrate Student Directory, Certificates, Documents, and Student Profile first because they expose the current layout limitations.
3. Migrate Fees, Placement, Reports, Settings, and Backup using the same bridge.
4. Run existing regression tests plus frontend build and EXE startup tests.
5. Remove legacy Qt view construction only after parity and multi-file behavior are verified.

## Safety Rules

- Never reset or replace the existing database.
- Never delete or rewrite existing records during migration.
- Preserve uploaded files byte-for-byte; uploads are copied by the existing `FileManager`.
- Keep the old Qt views until the React replacement has passed the full behavior test suite.
